"""Quest catalog typeclass for P04."""

from evennia.objects.objects import DefaultObject

from .objects import ObjectParent


class Quest(ObjectParent, DefaultObject):
    """Quest definition (catalog). State machine is P05."""

    def at_object_creation(self):
        self.db.quest_type = "side"
        self.db.level = 1
        self.db.stages = []
        self.db.conditions = []
        self.db.rewards = []
        self.db.next = None
        self.db.source = "canonical"

    def basetype_setup(self):
        super().basetype_setup()
        self.locks.add("get:false()")

    def is_available(self, char):
        if char.quest_state(self.db_key):
            return False
        for cond in self.db.conditions or []:
            kind = cond.get("kind")
            value = cond.get("value")
            if kind == "level":
                if char.realm_data().get("order", 1) < value:
                    return False
            elif kind == "quest":
                state = char.quest_state(value)
                if not state or state.get("status") != "completed":
                    return False
            elif kind == "flag":
                if not (char.db.flags or {}).get(value):
                    return False
        return True

    def stage_data(self, char):
        state = char.quest_state(self.db_key) or {}
        stage_no = state.get("stage", 1)
        for stage in self.db.stages or []:
            if stage.get("order") == stage_no:
                return stage
        return (self.db.stages or [{}])[0]

    def objective(self, char):
        return (self.stage_data(char) or {}).get("objective")