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

    def combat_round(self, skill=None):
        combat = self.db.combat
        if not combat or combat.get("status") != "active":
            return None
        from typeclasses.items import Item  # noqa: F401

        from evennia.objects.models import ObjectDB

        target = ObjectDB.objects.filter(id=combat["target"]).first()
        if not target:
            combat["status"] = "win"
            self.db.combat = combat
            return "win"

        rng = random.Random(combat["seed"] + combat["round"])
        stats = self.effective_stats()
        tstats = target.db.stats or {"hp": 50, "def": 5, "speed": 5}
        power = 1.0
        if skill:
            for s in game_data.combat()["skills"]:
                if s["id"] == skill or s["name"] == skill:
                    power = s.get("power", 1.0)
                    break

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

        combat["round"] += 1
        line = f"round {combat['round']}: hit={hit} crit={crit} dmg={damage}"
        combat["log"].append(line)
        if tstats.get("hp", 0) <= 0:
            combat["status"] = "win"
            self.progress_quest("kill", target.id)
        self.db.combat = combat
        return line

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