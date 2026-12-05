"""
Commands

Commands describe the input the account can do to the game.

"""

from evennia.commands.command import Command as BaseCommand

# from evennia import default_cmds


class Command(BaseCommand):
    """
    Base command (you may see this if a child command had no help text defined)

    Note that the class's `__doc__` string is used by Evennia to create the
    automatic help entry for the command, so make sure to document consistently
    here. Without setting one, the parent's docstring will show (like now).

    """

    # Each Command class implements the following methods, called in this order
    # (only func() is actually required):
    #
    #     - at_pre_cmd(): If this returns anything truthy, execution is aborted.
    #     - parse(): Should perform any extra parsing needed on self.args
    #         and store the result on self.
    #     - func(): Performs the actual work.
    #     - at_post_cmd(): Extra actions, often things done after
    #         every command, like prompts.
    #
    pass


# -------------------------------------------------------------
#
# The default commands inherit from
#
#   evennia.commands.default.muxcommand.MuxCommand.
#
# If you want to make sweeping changes to default commands you can
# uncomment this copy of the MuxCommand parent and add
#
#   COMMAND_DEFAULT_CLASS = "commands.command.MuxCommand"
#
# to your settings file. Be warned that the default commands expect
# the functionality implemented in the parse() method, so be
# careful with what you change.
#
# -------------------------------------------------------------

# from evennia.utils import utils
#
#
# class MuxCommand(Command):
#     """
#     This sets up the basis for a MUX command. The idea
#     is that most other Mux-related commands should just
#     inherit from this and don't have to implement much
#     parsing of their own unless they do something particularly
#     advanced.
#
#     Note that the class's __doc__ string (this text) is
#     used by Evennia to create the automatic help entry for
#     the command, so make sure to document consistently here.
#     """
#     def has_perm(self, srcobj):
#         """
#         This is called by the cmdhandler to determine
#         if srcobj is allowed to execute this command.
#         We just show it here for completeness - we
#         are satisfied using the default check in Command.
#         """
#         return super().has_perm(srcobj)
#
#     def at_pre_cmd(self):
#         """
#         This hook is called before self.parse() on all commands
#         """
#         pass
#
#     def at_post_cmd(self):
#         """
#         This hook is called after the command has finished executing
#         (after self.func()).
#         """
#         pass
#
#     def parse(self):
#         """
#         This method is called by the cmdhandler once the command name
#         has been identified. It creates a new set of member variables
#         that can be later accessed from self.func() (see below)
#
#         The following variables are available for our use when entering this
#         method (from the command definition, and assigned on the fly by the
#         cmdhandler):
#            self.key - the name of this command ('look')
#            self.aliases - the aliases of this cmd ('l')
#            self.permissions - permission string for this command
#            self.help_category - overall category of command
#
#            self.caller - the object calling this command
#            self.cmdstring - the actual command name used to call this
#                             (this allows you to know which alias was used,
#                              for example)
#            self.args - the raw input; everything following self.cmdstring.
#            self.cmdset - the cmdset from which this command was picked. Not
#                          often used (useful for commands like 'help' or to
#                          list all available commands etc)
#            self.obj - the object on which this command was defined. It is often
#                          the same as self.caller.
#
#         A MUX command has the following possible syntax:
#
#           name[ with several words][/switch[/switch..]] arg1[,arg2,...] [[=|,] arg[,..]]
#
#         The 'name[ with several words]' part is already dealt with by the
#         cmdhandler at this point, and stored in self.cmdname (we don't use
#         it here). The rest of the command is stored in self.args, which can
#         start with the switch indicator /.
#
#         This parser breaks self.args into its constituents and stores them in the
#         following variables:
#           self.switches = [list of /switches (without the /)]
#           self.raw = This is the raw argument input, including switches
#           self.args = This is re-defined to be everything *except* the switches
#           self.lhs = Everything to the left of = (lhs:'left-hand side'). If
#                      no = is found, this is identical to self.args.
#           self.rhs: Everything to the right of = (rhs:'right-hand side').
#                     If no '=' is found, this is None.
#           self.lhslist - [self.lhs split into a list by comma]
#           self.rhslist - [list of self.rhs split into a list by comma]
#           self.arglist = [list of space-separated args (stripped, including '=' if it exists)]
#
#           All args and list members are stripped of excess whitespace around the
#           strings, but case is preserved.
#         """
#         raw = self.args
#         args = raw.strip()
#
#         # split out switches
#         switches = []
#         if args and len(args) > 1 and args[0] == "/":
#             # we have a switch, or a set of switches. These end with a space.
#             switches = args[1:].split(None, 1)
#             if len(switches) > 1:
#                 switches, args = switches
#                 switches = switches.split('/')
#             else:
#                 args = ""
#                 switches = switches[0].split('/')
#         arglist = [arg.strip() for arg in args.split()]
#
#         # check for arg1, arg2, ... = argA, argB, ... constructs
#         lhs, rhs = args, None
#         lhslist, rhslist = [arg.strip() for arg in args.split(',')], []
#         if args and '=' in args:
#             lhs, rhs = [arg.strip() for arg in args.split('=', 1)]
#             lhslist = [arg.strip() for arg in lhs.split(',')]
#             rhslist = [arg.strip() for arg in rhs.split(',')]
#
#         # save to object properties:
#         self.raw = raw
#         self.switches = switches
#         self.args = args.strip()
#         self.arglist = arglist
#         self.lhs = lhs
#         self.lhslist = lhslist
#         self.rhs = rhs
#         self.rhslist = rhslist
#
#         # if the class has the account_caller property set on itself, we make
#         # sure that self.caller is always the account if possible. We also create
#         # a special property "character" for the puppeted object, if any. This
#         # is convenient for commands defined on the Account only.
#         if hasattr(self, "account_caller") and self.account_caller:
#             if utils.inherits_from(self.caller, "evennia.objects.objects.DefaultObject"):
#                 # caller is an Object/Character
#                 self.character = self.caller
#                 self.caller = self.caller.account
#             elif utils.inherits_from(self.caller, "evennia.accounts.accounts.DefaultAccount"):
#                 # caller was already an Account
#                 self.character = self.caller.get_puppet(self.session)
#             else:
#                 self.character = None


# ---------------------------------------------------------------------
# P02 game-engine commands
# ---------------------------------------------------------------------


class CmdStatus(Command):
    """Xem trạng thái nhân vật."""

    def func(self):
        c = self.caller
        s = c.effective_stats()
        realm = c.realm_data().get("name", c.realm)
        c.msg(
            f"Realm: {realm}\nExp: {c.exp}/{c.exp_to_next()}\nVàng: {c.gold}\n"
            f"Sinh Lực: {s.get('hp')}/{s.get('max_hp')}  Tấn Công: {s.get('atk')}  "
            f"Phòng Thủ: {s.get('def')}  Tốc Độ: {s.get('speed')}  "
            f"Trí Tuệ: {s.get('intelligence')}  Uy Nghi: {s.get('leadership')}"
        )


class CmdInventory(Command):
    """Xem túi đồ."""

    def func(self):
        inv = self.caller.inventory
        self.caller.msg("Túi đồ: " + (", ".join(inv) if inv else "(trống)"))


class CmdEquip(Command):
    """Trang bị item: equip <item_id>."""

    def func(self):
        item_id = self.args.strip()
        if not item_id:
            self.caller.msg("Dùng: equip <item_id>")
            return
        if self.caller.equip(item_id):
            self.caller.msg(f"Đã trang bị {item_id}.")
        else:
            self.caller.msg("Không thể trang bị item này.")


class CmdUnequip(Command):
    """Gỡ trang bị: unequip <weapon|armor>."""

    def func(self):
        slot = self.args.strip()
        if self.caller.unequip(slot):
            self.caller.msg(f"Đã gỡ {slot}.")
        else:
            self.caller.msg("Slot không hợp lệ.")


class CmdBuy(Command):
    """Mua item: buy <item_id>."""

    def func(self):
        from typeclasses.items import Item

        item_id = self.args.strip()
        item = Item.objects.filter(db_key=item_id).first()
        if not item:
            self.caller.msg("Không có item này.")
            return
        price = item.db.price or 0
        if self.caller.gold < price:
            self.caller.msg("Không đủ vàng.")
            return
        self.caller.db.gold = self.caller.gold - price
        self.caller.add_item(item_id)
        self.caller.msg(f"Đã mua {item_id} với {price} vàng.")


class CmdSell(Command):
    """Bán item: sell <item_id> (60% giá)."""

    def func(self):
        from typeclasses.items import Item

        item_id = self.args.strip()
        item = Item.objects.filter(db_key=item_id).first()
        if not item or item_id not in self.caller.inventory:
            self.caller.msg("Không có item trong túi.")
            return
        price = int((item.db.price or 0) * 0.6)
        self.caller.remove_item(item_id)
        self.caller.db.gold = self.caller.gold + price
        self.caller.msg(f"Đã bán {item_id} được {price} vàng.")


class CmdAttack(Command):
    """Tấn công: attack [skill]."""

    def func(self):
        c = self.caller
        if not c.db.combat:
            target = None
            if c.location:
                for t in c.location.contents_get(exclude=c):
                    if getattr(t, "db", None) and t.db.stats:
                        target = t
                        break
            if not target:
                c.msg("Không có mục tiêu.")
                return
            c.start_combat(target)
        c.msg(c.combat_round(self.args.strip() or None) or "Không có mục tiêu.")


class CmdSkill(Command):
    """Dùng kỹ năng: skill <tên|id>."""

    def func(self):
        skill = self.args.strip()
        c = self.caller
        if not skill:
            c.msg("Dùng: skill <tên>")
            return
        if not c.db.combat:
            c.msg("Chưa vào trận.")
            return
        c.msg(c.combat_round(skill) or "Không có mục tiêu.")


class CmdMap(Command):
    """Xem lối ra: map."""

    def func(self):
        loc = self.caller.location
        if not loc:
            self.caller.msg("Bạn không ở trong phòng.")
            return
        from typeclasses.exits import Exit
        from evennia.objects.models import ObjectDB

        exits = list(Exit.objects.filter(db_location=loc))
        if not exits:
            self.caller.msg("Không có lối ra.")
            return
        parts = []
        for e in exits:
            dest = ObjectDB.objects.filter(id=e.db_destination_id).first() if e.db_destination_id else None
            parts.append(f"{e.key}->{dest.key if dest else '?'}")
        self.caller.msg("Lối ra: " + ", ".join(parts))


class CmdWorldTime(Command):
    """Xem thời gian thế giới: world time."""

    def func(self):
        from typeclasses.worldstate import get_world_state

        state = get_world_state()
        self.caller.msg(f"Ngày thế giới: {state.db.day if state else 1}")


class CmdWorldAdvance(Command):
    """Tăng ngày: world advance [n]."""

    def func(self):
        from typeclasses.worldstate import get_world_state

        state = get_world_state()
        if not state:
            self.caller.msg("Chưa có WorldState.")
            return
        try:
            n = int(self.args.strip() or 1)
        except ValueError:
            n = 1
        state.db.day = (state.db.day or 1) + max(1, n)
        events = list(state.db.events or [])
        events.append({"day": state.db.day, "type": "time", "message": f"advance {n}"})
        state.db.events = events
        self.caller.msg(f"Đã tăng {n} ngày. Ngày hiện tại: {state.db.day}")
        try:
            from ai import gateway

            ev = gateway.generate_event(self.caller)
            evs = list(state.db.events or [])
            evs.append(
                {
                    "day": state.db.day,
                    "type": "story",
                    "message": ev.get("message", ""),
                    "title": ev.get("title", ""),
                }
            )
            state.db.events = evs
            self.caller.msg(f"Sự kiện: {ev.get('title', '')} — {ev.get('message', '')}")
        except Exception:
            pass


class CmdWorldLog(Command):
    """Xem nhật ký thế giới: world log."""

    def func(self):
        from typeclasses.worldstate import get_world_state

        state = get_world_state()
        events = (state.db.events if state else []) or []
        if not events:
            self.caller.msg("Chưa có sự kiện.")
            return
        for e in events[-10:]:
            self.caller.msg(f"[ngày {e.get('day')}] {e.get('type')}: {e.get('message')}")


class CmdQuest(Command):
    """Xem/nhận/từ bỏ quest: quest | quest accept <id> | quest abandon <id>."""

    def func(self):
        c = self.caller
        args = self.args.strip()
        if not args:
            qs = c.available_quests()
            if not qs:
                c.msg("Không có quest khả dụng.")
                return
            c.msg("Quest khả dụng: " + ", ".join(q.db_key for q in qs))
            return
        parts = args.split(None, 1)
        action = parts[0]
        qid = parts[1] if len(parts) > 1 else ""
        if action == "accept":
            ok, msg = c.accept_quest(qid)
            c.msg(msg)
        elif action == "abandon":
            c.msg("Đã từ bỏ." if c.abandon_quest(qid) else "Không thể từ bỏ.")
        else:
            c.msg("Dùng: quest | quest accept <id> | quest abandon <id>")


class CmdTalk(Command):
    """Nói chuyện NPC: talk <npc>."""

    def func(self):
        c = self.caller
        key = self.args.strip()
        if not key:
            c.msg("Dùng: talk <npc>")
            return
        target = None
        if c.location:
            for o in c.location.contents_get():
                if o.db_key == key or o.name == key:
                    target = o
                    break
        if not target:
            c.msg("Không thấy NPC.")
            return
        c.progress_quest("talk", target.id)
        from ai import gateway

        reply = gateway.generate_dialogue(c, target, self.args.strip())
        c.msg(f"{target.name}: {reply}")
        from typeclasses.quests import Quest

        qmap = {q["id"]: q.get("title") for q in game_data.quests()}
        offers = []
        for qid in target.db.quest_ids or []:
            q = Quest.objects.filter(db_key=qid).first()
            if q and q.is_available(c):
                offers.append(f"{qmap.get(qid, qid)} ({qid})")
        if offers:
            c.msg("Có nhiệm vụ: " + ", ".join(offers) + " (dùng 'quest accept <id>')")


class CmdAI(Command):
    """Hỏi AI hoặc bật/tắt: ai <câu hỏi> | ai on|off|status."""

    def func(self):
        from evennia import settings

        from ai import gateway

        arg = self.args.strip()
        low = arg.lower()
        if low in ("on", "off", "status"):
            if low == "status":
                self.caller.msg(f"AI: {'bật' if getattr(settings, 'AI_ENABLED', False) else 'tắt'}")
                return
            settings.AI_ENABLED = low == "on"
            self.caller.msg(f"Đã {'bật' if settings.AI_ENABLED else 'tắt'} AI.")
            return
        if not arg:
            self.caller.msg("Dùng: ai <câu hỏi> | ai on|off|status")
            return
        self.caller.msg(gateway.ask(arg))


class CmdNarrative(Command):
    """AI mô tả cảnh: narrative."""

    def func(self):
        from ai import gateway

        self.caller.msg(gateway.generate_narrative(self.caller))


# ---------------------------------------------------------------------
# v0.2.0 gameplay commands
# ---------------------------------------------------------------------


class CmdCultivate(Command):
    """Tu luyện: cultivate."""

    def func(self):
        self.caller.msg(self.caller.cultivate())


class CmdBreakthrough(Command):
    """Đột phá cảnh giới: breakthrough."""

    def func(self):
        ok, msg = self.caller.breakthrough()
        self.caller.msg(msg)


class CmdShop(Command):
    """Xem cửa hàng NPC: shop."""

    def func(self):
        c = self.caller
        if not c.location:
            c.msg("Bạn không ở trong phòng.")
            return
        npc = None
        for o in c.location.contents_get(exclude=c):
            if getattr(o, "db", None) and o.db.is_npc:
                npc = o
                break
        if not npc:
            c.msg("Không có NPC bán hàng ở đây.")
            return
        from typeclasses.items import Item

        items = Item.objects.all()
        c.msg(f"Cửa hàng của {npc.name}:")
        for it in items:
            c.msg(f"  {it.db_key} — {it.db.price or 0} vàng (buy {it.db_key})")


class CmdReputation(Command):
    """Xem danh vọng: reputation | reputation <faction_id>."""

    def func(self):
        c = self.caller
        arg = self.args.strip()
        if arg:
            c.msg(f"Danh vọng {arg}: {c.reputation_of(arg)}")
            return
        rep = c.reputation
        if not rep:
            c.msg("Chưa có danh vọng.")
            return
        for fid, val in rep.items():
            c.msg(f"  {fid}: {val}")


class CmdCraft(Command):
    """Chế tạo: craft | craft <recipe_id>."""

    def func(self):
        import game_data

        c = self.caller
        arg = self.args.strip()
        if not arg:
            c.msg("Công thức: " + ", ".join(r["id"] for r in game_data.recipes()))
            return
        ok, msg = c.craft(arg)
        c.msg(msg)


class CmdDaily(Command):
    """Quest hằng ngày: daily | daily accept <quest_id>."""

    def func(self):
        import game_data

        c = self.caller
        c.refresh_daily()
        parts = self.args.strip().split(None, 1)
        if parts and parts[0] == "accept" and len(parts) > 1:
            ok, msg = c.accept_daily(parts[1])
            c.msg(msg)
            return
        c.msg("Quest hằng ngày: " + ", ".join(d["quest_id"] for d in game_data.daily()))
