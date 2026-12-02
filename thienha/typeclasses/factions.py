"""Faction typeclass for P03 world engine."""

from evennia.objects.objects import DefaultObject

from .objects import ObjectParent


class Faction(ObjectParent, DefaultObject):
    """Faction/sect catalog object."""

    def at_object_creation(self):
        self.db.faction_name = ""
        self.db.leader_id = None
        self.db.region_id = None
        self.db.description = ""

    def basetype_setup(self):
        super().basetype_setup()
        self.locks.add("get:false()")