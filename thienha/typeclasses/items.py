"""Item typeclass for P02 catalog objects."""

from evennia.objects.objects import DefaultObject

from .objects import ObjectParent


class Item(ObjectParent, DefaultObject):
    """Catalog item: type, stats, price, rarity."""

    def at_object_creation(self):
        self.db.item_type = "misc"
        self.db.item_stats = {}
        self.db.price = 0
        self.db.rarity = "common"
        self.db.description = ""

    def basetype_setup(self):
        super().basetype_setup()
        self.locks.add("get:false()")