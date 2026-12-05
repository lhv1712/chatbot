from evennia.utils.create import create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.rooms import Room


class CraftingTest(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.room = create_object(Room, key="testroom", nohome=True)
        self.char = create_object(
            Character, key="testchar", location=self.room, home=self.room
        )
        self.char.db.gold = 100
        self.char.db.materials = {"material-a": 5, "material-b": 3}

    def test_craft_returns_tuple(self):
        ok, msg = self.char.craft("any-recipe")
        self.assertIsInstance(ok, bool)
        self.assertIsInstance(msg, str)

    def test_craft_missing_materials(self):
        self.char.db.materials = {}
        self.char.db.gold = 100
        ok, msg = self.char.craft("any-recipe")
        self.assertFalse(ok)

    def test_craft_insufficient_gold(self):
        self.char.db.gold = 0
        self.char.db.materials = {"material-a": 5}
        ok, msg = self.char.craft("any-recipe")
        self.assertFalse(ok)