"""
Characters

Characters are (by default) Objects setup to be puppeted by Accounts.
They are what you "see" in game. The Character class in this module
is setup to be the "default" character type created by the default
creation commands.

P02: stats, cultivation, inventory, equipment, deterministic combat.
"""

import random

import game_data
from evennia.objects.objects import DefaultCharacter

from .objects import ObjectParent


class Character(ObjectParent, DefaultCharacter):
    """
    Player character with P02 game-engine state stored in attributes.
    """

    def at_object_creation(self):
        self.db.stats = self._base_stats()
        self.db.realm = "realm-1"
        self.db.exp = 0
        self.db.gold = 0
        self.db.inventory = []
        self.db.equipment = {"weapon": None, "armor": None}
        self.db.traits = []
        self.db.combat = None
        self.db.quests = {}
        self.db.flags = {}
        self.db.cultivation = 0
        self.db.breakthrough_attempts = 0
        self.db.mana = None
        self.db.skill_cooldowns = {}
        self.db.reputation = {}
        self.db.materials = {}
        self.db.daily = {}
        self.db.daily_day = 0
        self.db.spawn = "duong-phu"

    @staticmethod
    def _base_stats():
        base = dict(game_data.base_stats())
        base["max_hp"] = base["hp"]
        base.setdefault("intelligence", 10)
        base.setdefault("leadership", 5)
        return base

    # ---- properties -------------------------------------------------
    @property
    def stats(self):
        return self.db.stats or self._base_stats()

    @property
    def realm(self):
        return self.db.realm or "realm-1"

    @property
    def exp(self):
        return self.db.exp or 0

    @property
    def gold(self):
        return self.db.gold or 0

    @property
    def inventory(self):
        return self.db.inventory or []

    @property
    def equipment(self):
        return self.db.equipment or {"weapon": None, "armor": None}

    @property
    def cultivation(self):
        return self.db.cultivation or 0

    @property
    def materials(self):
        return self.db.materials or {}

    @property
    def reputation(self):
        return self.db.reputation or {}

    @property
    def spawn(self):
        return self.db.spawn or "duong-phu"

    @property
    def max_mana(self):
        return 10 + int(self.stats.get("intelligence", 10)) * 2

    @property
    def mana(self):
        if self.db.mana is None:
            self.db.mana = self.max_mana
        return self.db.mana

    # ---- derived ----------------------------------------------------
    def effective_stats(self):
        stats = dict(self.stats)
        for slot, item_id in self.equipment.items():
            if not item_id:
                continue
            item = self._find_item(item_id)
            if not item:
                continue
            for key, value in (item.db.item_stats or {}).items():
                stats[key] = stats.get(key, 0) + value
        stats["max_hp"] = stats.get("hp", 0)
        return stats

    def _find_item(self, item_id):
        from typeclasses.items import Item

        return Item.objects.filter(db_key=item_id).first()

    # ---- cultivation ------------------------------------------------
    def realm_data(self):
        for realm in game_data.realms():
            if realm["id"] == self.realm:
                return realm
        return game_data.realms()[0]

    def exp_to_next(self):
        return self.realm_data().get("exp_to_next", 0)

    def gain_exp(self, amount):
        self.db.exp = self.exp + max(0, int(amount))
        leveled = False
        while True:
            need = self.exp_to_next()
            if need <= 0 or self.db.exp < need:
                break
            self.db.exp -= need
            self._advance_realm()
            leveled = True
        return leveled

    def _advance_realm(self):
        realms = game_data.realms()
        idx = next((i for i, r in enumerate(realms) if r["id"] == self.realm), 0)
        if idx + 1 < len(realms):
            self.db.realm = realms[idx + 1]["id"]

    # ---- cultivation (active) --------------------------------------
    def cultivation_max(self):
        need = self.exp_to_next()
        return need if need > 0 else 100000

    def cultivate(self):
        cmax = self.cultivation_max()
        if self.cultivation >= cmax:
            return "Tu vi đã đầy, hãy dùng 'breakthrough' để đột phá."
        order = self.realm_data().get("order", 1)
        gain = max(1, int(self.stats.get("intelligence", 10)) // 2 + order * 5)
        self.db.cultivation = min(cmax, self.cultivation + gain)
        if self.db.cultivation >= cmax:
            return f"Tu vi đầy ({self.db.cultivation}/{cmax}). Sẵn sàng đột phá!"
        return f"Tu luyện +{gain} tu vi ({self.db.cultivation}/{cmax})."

    def breakthrough(self):
        cmax = self.cultivation_max()
        if self.cultivation < cmax:
            return False, f"Tu vi chưa đầy ({self.cultivation}/{cmax})."
        attempts = int(self.db.breakthrough_attempts or 0)
        order = self.realm_data().get("order", 1)
        chance = max(0.05, min(0.95, 0.5 + (int(self.stats.get("intelligence", 10)) - order * 10) / 200))
        rng = random.Random((abs(hash(self.id)) & 0xFFFFFFFF) ^ attempts)
        self.db.breakthrough_attempts = attempts + 1
        if rng.random() <= chance:
            self.db.cultivation = 0
            self._advance_realm()
            growth = game_data.growth()
            stats = dict(self.stats)
            for key, step in growth.items():
                stats[key] = stats.get(key, 0) + int(step)
            stats["max_hp"] = stats.get("hp", 0)
            self.db.stats = stats
            self.db.mana = self.max_mana
            realm = self.realm_data().get("name", self.realm)
            return True, f"Đột phá thành công! Đạt {realm}."
        lost = cmax // 2
        self.db.cultivation = max(0, cmax - lost)
        return False, f"Đột phá thất bại! Mất {lost} tu vi (còn {self.db.cultivation}/{cmax})."

    # ---- inventory/equipment ---------------------------------------
    def add_item(self, item_id):
        inv = list(self.inventory)
        if item_id not in inv:
            inv.append(item_id)
        self.db.inventory = inv
        self.progress_quest("collect", item_id)

    def remove_item(self, item_id):
        inv = [i for i in self.inventory if i != item_id]
        self.db.inventory = inv

    def equip(self, item_id):
        item = self._find_item(item_id)
        if not item or item_id not in self.inventory:
            return False
        slot = item.db.item_type
        if slot not in ("weapon", "armor"):
            return False
        eq = dict(self.equipment)
        eq[slot] = item_id
        self.db.equipment = eq
        return True

    def unequip(self, slot):
        eq = dict(self.equipment)
        if slot not in eq:
            return False
        eq[slot] = None
        self.db.equipment = eq
        return True

    # ---- combat -----------------------------------------------------
    def start_combat(self, target):
        self.db.combat = {
            "target": target.id,
            "round": 0,
            "seed": (abs(hash(target.id)) & 0xFFFFFFFF) ^ self.id,
            "log": [],
            "status": "active",
        }

    def _skill_def(self, skill):
        for s in game_data.combat()["skills"]:
            if s["id"] == skill or s["name"] == skill:
                return s
        return None

    def combat_round(self, skill=None):
        combat = self.db.combat
        if not combat or combat.get("status") != "active":
            return None
        from evennia.objects.models import ObjectDB

        target = ObjectDB.objects.filter(id=combat["target"]).first()
        if not target:
            combat["status"] = "win"
            self.db.combat = combat
            return "win"

        rng = random.Random(combat["seed"] + combat["round"])
        stats = self.effective_stats()
        tstats = target.db.stats or {"hp": 50, "def": 5, "speed": 5}
        round_no = combat["round"]
        lines = []

        power = 1.0
        skill_def = self._skill_def(skill) if skill else None
        if skill_def:
            power = skill_def.get("power", 1.0)
            cost = int(skill_def.get("cost", 0))
            resource = skill_def.get("resource")
            cooldown = int(skill_def.get("cooldown", 0))
            if cooldown and round_no < int((self.db.skill_cooldowns or {}).get(skill_def["id"], 0)):
                remain = int((self.db.skill_cooldowns or {}).get(skill_def["id"], 0)) - round_no
                return f"Kỹ năng {skill_def['name']} chưa hồi (còn {remain} vòng)."
            if resource == "mana":
                if self.mana < cost:
                    return f"Không đủ mana ({self.mana}/{cost})."
                self.db.mana = self.mana - cost
            elif resource == "hp":
                if self.stats.get("hp", 0) <= cost:
                    return "Không đủ HP."
                cur = dict(self.stats)
                cur["hp"] = cur.get("hp", 0) - cost
                self.db.stats = cur
                stats = self.effective_stats()
            if cooldown:
                cds = dict(self.db.skill_cooldowns or {})
                cds[skill_def["id"]] = round_no + cooldown + 1
                self.db.skill_cooldowns = cds

        hit_chance = max(0.5, min(0.95, 0.7 + (stats["speed"] - tstats.get("speed", 5)) / 100))
        crit_chance = 0.05 + stats["speed"] / 1000
        hit = rng.random() <= hit_chance
        crit = rng.random() <= crit_chance
        damage = 0
        if hit:
            damage = max(1, stats["atk"] - tstats.get("def", 0) / 2) * power
            if crit:
                damage *= 1.5
            damage = int(round(damage))
            tstats["hp"] = tstats.get("hp", 0) - damage
            target.db.stats = tstats

        combat["round"] = round_no + 1
        lines.append(f"vòng {combat['round']}: bạn đánh hit={hit} crit={crit} dmg={damage}")
        combat["log"].append(lines[-1])

        if tstats.get("hp", 0) <= 0:
            combat["status"] = "win"
            self.db.combat = combat
            self.progress_quest("kill", target.id)
            lines.append(f"Chiến thắng! {target.name} bị hạ.")
            lines.extend(self.roll_loot(target))
            return "\n".join(lines)

        ehit_chance = max(0.5, min(0.95, 0.7 + (tstats.get("speed", 5) - stats["speed"]) / 100))
        ehit = rng.random() <= ehit_chance
        ecrit = rng.random() <= (0.05 + tstats.get("speed", 5) / 1000)
        edmg = 0
        if ehit:
            edmg = max(1, tstats.get("atk", 5) - stats.get("def", 0) / 2)
            if ecrit:
                edmg *= 1.5
            edmg = int(round(edmg))
            cur = dict(self.stats)
            cur["hp"] = max(0, cur.get("hp", 0) - edmg)
            self.db.stats = cur
        lines.append(f"{target.name} phản công hit={ehit} crit={ecrit} dmg={edmg}")
        combat["log"].append(lines[-1])

        if self.stats.get("hp", 0) <= 0:
            combat["status"] = "lost"
            lost = self.collapse()
            lines.append(f"Bạn gục ngã, mất {lost} vàng, được đưa về {self.spawn}.")
            return "\n".join(lines)

        self.db.combat = combat
        return "\n".join(lines)

    def roll_loot(self, target):
        tables = game_data.loot()
        entries = tables.get(target.key) or tables.get("*") or []
        msgs = []
        rng = random.Random((abs(hash(target.id)) & 0xFFFFFFFF) ^ (self.id * 7))
        for e in entries:
            if rng.random() <= e.get("chance", 1.0):
                qty = rng.randint(int(e.get("qty_min", 1)), int(e.get("qty_max", 1)))
                for _ in range(qty):
                    self.add_item(e["item_id"])
                msgs.append(f"Nhặt được {qty}x {e['item_id']}.")
            gmin = int(e.get("gold_min", 0))
            gmax = int(e.get("gold_max", 0))
            if gmax > 0:
                g = rng.randint(gmin, gmax)
                self.db.gold = self.gold + g
                msgs.append(f"Nhặt được {g} vàng.")
        return msgs

    def collapse(self):
        lost = int(self.gold * 0.1)
        self.db.gold = max(0, self.gold - lost)
        self.respawn()
        return lost

    def respawn(self):
        from typeclasses.rooms import Room

        room = Room.objects.filter(db_key=self.spawn).first()
        if room:
            self.move_to(room)
        stats = dict(self.stats)
        stats["hp"] = stats.get("max_hp", stats.get("hp", 100))
        self.db.stats = stats
        self.db.mana = self.max_mana
        self.db.combat = None

    # ---- quests (P05) ----------------------------------------------
    def at_object_location(self, new_location):
        if new_location:
            self.progress_quest("reach", new_location.id)

    def quest_state(self, quest_id):
        return (self.db.quests or {}).get(quest_id)

    def available_quests(self):
        from typeclasses.quests import Quest

        out = []
        for q in Quest.objects.all():
            if q.is_available(self):
                out.append(q)
        return out

    def accept_quest(self, quest_id):
        from typeclasses.quests import Quest

        q = Quest.objects.filter(db_key=quest_id).first()
        if not q or not q.is_available(self):
            return False, "Không thể nhận quest."
        quests = dict(self.db.quests or {})
        quests[quest_id] = {
            "status": "active",
            "stage": 1,
            "counts": {},
            "accepted_day": self._world_day(),
        }
        self.db.quests = quests
        self._world_event("quest_accept", f"nhận quest {q.db_key}", quest_id)
        return True, f"Đã nhận quest {q.db_key}."

    def progress_quest(self, kind, target, amount=1):
        changed = False
        for qid, state in list((self.db.quests or {}).items()):
            if state.get("status") != "active":
                continue
            from typeclasses.quests import Quest

            q = Quest.objects.filter(db_key=qid).first()
            if not q:
                continue
            obj = q.objective(self)
            if not obj or obj.get("kind") != kind:
                continue
            if str(obj.get("target")) != str(target):
                continue
            key = str(state.get("stage", 1))
            counts = dict(state.get("counts") or {})
            counts[key] = counts.get(key, 0) + amount
            state["counts"] = counts
            need = obj.get("count", 1)
            if counts[key] >= need:
                self.complete_quest(qid)
            else:
                quests = dict(self.db.quests or {})
                quests[qid] = state
                self.db.quests = quests
            changed = True
        return changed

    def complete_quest(self, quest_id):
        from typeclasses.quests import Quest

        q = Quest.objects.filter(db_key=quest_id).first()
        quests = dict(self.db.quests or {})
        state = quests.get(quest_id)
        if not q or not state or state.get("status") != "active":
            return False
        state["status"] = "completed"
        quests[quest_id] = state
        self.db.quests = quests
        self._apply_rewards(q)
        self._world_event("quest_complete", f"hoàn thành {q.db_key}", quest_id)
        return True

    def abandon_quest(self, quest_id):
        quests = dict(self.db.quests or {})
        if quest_id not in quests or quests[quest_id].get("status") != "active":
            return False
        quests[quest_id]["status"] = "abandoned"
        self.db.quests = quests
        self._world_event("quest_abandon", f"từ bỏ {quest_id}", quest_id)
        return True

    def _apply_rewards(self, quest):
        for r in quest.db.rewards or []:
            kind = r.get("kind")
            value = r.get("value", 0)
            if kind == "exp":
                self.gain_exp(value)
            elif kind == "currency":
                self.db.gold = self.gold + value
            elif kind == "item":
                self.add_item(r.get("item_id") or value)

    def adjust_relationship(self, npc_id, delta):
        from evennia.objects.models import ObjectDB

        npc = ObjectDB.objects.filter(id=npc_id).first()
        if not npc:
            return
        rel = dict(npc.db.relationship or {})
        rel[str(self.id)] = max(-100, min(100, rel.get(str(self.id), 0) + delta))
        npc.db.relationship = rel

    # ---- reputation (factions) -------------------------------------
    def reputation_of(self, faction_id):
        return int((self.db.reputation or {}).get(faction_id, 0))

    def add_reputation(self, faction_id, delta):
        rep = dict(self.db.reputation or {})
        rep[faction_id] = max(-100, min(100, rep.get(faction_id, 0) + int(delta)))
        self.db.reputation = rep
        return rep[faction_id]

    # ---- crafting ---------------------------------------------------
    def craft(self, recipe_id):
        recipe = next((r for r in game_data.recipes() if r["id"] == recipe_id), None)
        if not recipe:
            return False, "Không có công thức này."
        mats = dict(self.materials)
        for item_id, need in (recipe.get("materials") or {}).items():
            if mats.get(item_id, 0) < int(need):
                return False, f"Thiếu nguyên liệu {item_id} (cần {need})."
        gold_cost = int(recipe.get("gold_cost", 0))
        if self.gold < gold_cost:
            return False, f"Không đủ vàng (cần {gold_cost})."
        for item_id, need in (recipe.get("materials") or {}).items():
            mats[item_id] = mats.get(item_id, 0) - int(need)
            if mats[item_id] <= 0:
                mats.pop(item_id, None)
        self.db.materials = mats
        self.db.gold = self.gold - gold_cost
        result = recipe.get("result") or {}
        item_id = result.get("item_id")
        qty = int(result.get("qty", 1))
        for _ in range(qty):
            self.add_item(item_id)
        self.progress_quest("craft", recipe_id)
        self.add_reputation("duong-gia", 1)
        return True, f"Chế tạo thành công {qty}x {item_id}."

    def add_material(self, item_id, qty=1):
        mats = dict(self.materials)
        mats[item_id] = mats.get(item_id, 0) + int(qty)
        self.db.materials = mats

    # ---- daily quests ----------------------------------------------
    def _is_daily(self, quest_id):
        return any(d.get("quest_id") == quest_id for d in game_data.daily())

    def refresh_daily(self):
        day = self._world_day()
        if int(self.db.daily_day or 0) == day:
            return False
        quests = dict(self.db.quests or {})
        daily = dict(self.db.daily or {})
        for d in game_data.daily():
            qid = d.get("quest_id")
            state = quests.get(qid)
            if state and state.get("status") in ("completed", "abandoned"):
                quests.pop(qid, None)
            daily.pop(qid, None)
        self.db.quests = quests
        self.db.daily = daily
        self.db.daily_day = day
        return True

    def accept_daily(self, quest_id):
        if not self._is_daily(quest_id):
            return False, "Quest này không phải quest hằng ngày."
        self.refresh_daily()
        quests = dict(self.db.quests or {})
        if quest_id in quests and quests[quest_id].get("status") == "active":
            return False, "Bạn đã nhận quest này hôm nay."
        quests[quest_id] = {
            "status": "active",
            "stage": 1,
            "counts": {},
            "accepted_day": self._world_day(),
            "daily": True,
        }
        self.db.quests = quests
        daily = dict(self.db.daily or {})
        daily[quest_id] = {"accepted_day": self._world_day()}
        self.db.daily = daily
        self._world_event("quest_accept", f"nhận quest hằng ngày {quest_id}", quest_id)
        return True, f"Đã nhận quest hằng ngày {quest_id}."

    def _world_day(self):
        from typeclasses.worldstate import get_world_state

        state = get_world_state()
        return state.db.day if state else 1

    def _world_event(self, type_, message, quest_id=None):
        from typeclasses.worldstate import get_world_state

        state = get_world_state()
        if not state:
            return
        events = list(state.db.world_events or [])
        events.append(
            {
                "day": state.db.day,
                "type": type_,
                "message": message,
                "quest_id": quest_id,
            }
        )
        state.db.world_events = events