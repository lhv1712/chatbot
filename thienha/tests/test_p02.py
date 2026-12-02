from evennia.utils.create import create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.items import Item
from typeclasses.objects import Object
from typeclasses.rooms import Room


class P02GameEngineTest(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.room = create_object(Room, key="testroom", nohome=True)
        self.char = create_object(
            Character, key="testchar", location=self.room, home=self.room
        )
        self.item = create_object(Item, key="test-weapon", nohome=True)
        self.item.db.item_type = "weapon"
        self.item.db.item_stats = {"atk": 5}
        self.item.db.price = 50

    def test_initial_state(self):
        self.assertEqual(self.char.gold, 0)
        self.assertEqual(self.char.realm, "realm-1")
        self.assertEqual(self.char.stats["hp"], 100)

    def test_buy_equip_sell(self):
        self.char.db.gold = 100
        self.char.add_item("test-weapon")
        self.assertTrue(self.char.equip("test-weapon"))
        self.assertEqual(self.char.effective_stats()["atk"], 15)
        self.char.remove_item("test-weapon")
        self.assertEqual(self.char.inventory, [])

    def test_progression(self):
        self.char.gain_exp(1000)
        self.assertEqual(self.char.realm, "realm-2")

    def test_combat_deterministic(self):
        dummy = create_object(
            Object, key="dummy", location=self.room, home=self.room
        )
        dummy.db.stats = {"hp": 50, "def": 5, "speed": 5, "atk": 5}

        self.char.start_combat(dummy)
        first = [self.char.combat_round() for _ in range(3)]

        dummy.db.stats = {"hp": 50, "def": 5, "speed": 5, "atk": 5}
        self.char.start_combat(dummy)
        second = [self.char.combat_round() for _ in range(3)]

        self.assertEqual(first, second)

    def test_save_reload(self):
        self.char.db.gold = 777
        self.char.add_item("test-weapon")
        self.char.save()

        reloaded = Character.objects.get(id=self.char.id)
        self.assertEqual(reloaded.gold, 777)
        self.assertIn("test-weapon", reloaded.inventory)