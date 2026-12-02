"""WorldState singleton for P03 world time and events."""

from evennia.objects.objects import DefaultObject

from .objects import ObjectParent


class WorldState(ObjectParent, DefaultObject):
    """Singleton world state: day + event log."""

    def at_object_creation(self):
        self.db.day = 1
        self.db.events = []
        self.db.timeline = []
        self.db.world_events = []

    def basetype_setup(self):
        super().basetype_setup()
        self.locks.add("get:false()")


def get_world_state():
    return WorldState.objects.filter(db_key="world-state").first()