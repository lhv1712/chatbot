"""Office/rank catalog typeclass for P04 (quan chế)."""

from evennia.objects.objects import DefaultObject

from .objects import ObjectParent


class Office(ObjectParent, DefaultObject):
    """Office/rank entry from ranks.json."""

    def at_object_creation(self):
        self.db.office_name = ""
        self.db.category = "civil"
        self.db.rank = None
        self.db.quantity = None
        self.db.note = None
        self.db.parent = None
        self.db.duties = ""

    def basetype_setup(self):
        super().basetype_setup()
        self.locks.add("get:false()")