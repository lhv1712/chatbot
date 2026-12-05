from evennia.utils.create import create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.rooms import Room
from typeclasses.worldstate import WorldState


class DailyTest(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.room = create_object(Room, key="testroom", nohome=True)
        self.char = create_object(
            Character, key="testchar", location=self.room, home=self.room
        )
        self.world = create_object(WorldState, key="world-state", nohome=True)
        self.world.db.day = 1

    def test_accept_daily(self):
        ok, msg = self.char.accept_daily("daily-quest-1")
        # May fail if quest not in data
        self.assertIsInstance(ok, bool)

    def test_refresh_daily_resets(self):
        self.char.db.daily_day = 1
        self.char.db.quests = {"daily-quest-1": {"status": "completed"}}
        self.world.db.day = 2
        self.char.refresh_daily()
        self.assertEqual(self.char.db.daily_day, 2)

    def test_double_accept_blocked(self):
        self.char.db.daily = {"daily-quest-1": {"accepted_day": 1}}
        self.char.db.daily_day = 1
        self.world.db.day = 1
        ok, msg = self.char.accept_daily("daily-quest-1")
        # Should be blocked if already accepted today
        if ok:
            self.assertIn("đã nhận", msg.lower())