from evennia.utils.create import create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.objects import Object
from typeclasses.rooms import Room


class CombatV2Test(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.room = create_object(Room, key="testroom", nohome=True)
        self.char = create_object(
            Character, key="testchar", location=self.room, home=self.room
        )
        self.char.db.stats = {
            "hp": 100, "max_hp": 100, "atk": 10, "def": 8,
            "speed": 10, "intelligence": 10, "leadership": 5,
        }
        self.char.db.mana = 50
        self.target = create_object(
            Object, key="enemy", location=self.room, home=self.room
        )
        self.target.db.stats = {"hp": 60, "def": 5, "speed": 5, "atk": 8}

    def test_enemy_retaliates(self):
        self.char.start_combat(self.target)
        hp_before = self.char.stats["hp"]
        self.char.combat_round()
        # Enemy may hit or miss; HP should be <= before
        self.assertLessEqual(self.char.stats["hp"], hp_before)

    def test_skill_mana_cost(self):
        self.char.start_combat(self.target)
        mana_before = self.char.mana
        self.char.combat_round("ban-cung")
        self.assertLess(self.char.mana, mana_before)

    def test_skill_cooldown(self):
        self.char.start_combat(self.target)
        self.char.combat_round("ban-cung")
        result = self.char.combat_round("ban-cung")
        self.assertIn("chưa hồi", result.lower())

    def test_collapse_respawn(self):
        self.char.db.stats["hp"] = 1
        self.char.db.gold = 100
        self.char.db.stats["speed"] = 1  # low speed = enemy hits more
        self.target.db.stats["atk"] = 999
        self.target.db.stats["speed"] = 999  # high speed = always hits
        self.char.start_combat(self.target)
        self.char.combat_round()
        self.assertEqual(self.char.stats["hp"], self.char.stats["max_hp"])
        self.assertEqual(self.char.gold, 90)
        self.assertIsNone(self.char.db.combat)

    def test_win_loot(self):
        self.target.db.stats["hp"] = 1
        self.char.start_combat(self.target)
        result = self.char.combat_round()
        self.assertIn("chiến thắng", result.lower())