from unittest.mock import patch
from evennia.utils.create import create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.rooms import Room


class CultivationTest(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.room = create_object(Room, key="testroom", nohome=True)
        self.char = create_object(
            Character, key="testchar", location=self.room, home=self.room
        )

    def test_cultivate_increases_progress(self):
        initial = self.char.cultivation
        self.char.cultivate()
        self.assertGreater(self.char.cultivation, initial)

    def test_cultivate_full_stops(self):
        self.char.db.cultivation = self.char.cultivation_max()
        result = self.char.cultivate()
        self.assertIn("đầy", result.lower())

    def test_breakthrough_success(self):
        self.char.db.cultivation = self.char.cultivation_max()
        realm_before = self.char.realm
        with patch("random.Random") as mock_rng:
            mock_rng.return_value.random.return_value = 0.1  # low = success
            ok, msg = self.char.breakthrough()
        self.assertTrue(ok)
        self.assertNotEqual(self.char.realm, realm_before)
        self.assertEqual(self.char.cultivation, 0)

    def test_breakthrough_fail_loses_progress(self):
        self.char.db.cultivation = self.char.cultivation_max()
        with patch("random.Random") as mock_rng:
            mock_rng.return_value.random.return_value = 0.99  # high = fail
            ok, msg = self.char.breakthrough()
        self.assertFalse(ok)
        self.assertLess(self.char.cultivation, self.char.cultivation_max())
        self.assertGreaterEqual(self.char.cultivation, 0)

    def test_breakthrough_incomplete_fails(self):
        self.char.db.cultivation = 0
        ok, msg = self.char.breakthrough()
        self.assertFalse(ok)
        self.assertIn("chưa đầy", msg.lower())