from evennia.utils.create import create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.rooms import Room


class ReputationTest(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.room = create_object(Room, key="testroom", nohome=True)
        self.char = create_object(
            Character, key="testchar", location=self.room, home=self.room
        )

    def test_add_reputation(self):
        self.char.add_reputation("faction-a", 10)
        self.assertEqual(self.char.reputation_of("faction-a"), 10)

    def test_reputation_clamp(self):
        self.char.add_reputation("faction-a", 200)
        self.assertEqual(self.char.reputation_of("faction-a"), 100)
        self.char.add_reputation("faction-a", -300)
        self.assertEqual(self.char.reputation_of("faction-a"), -100)

    def test_unknown_faction_ignored(self):
        # Should not crash
        self.char.add_reputation("unknown", 50)
        self.assertEqual(self.char.reputation_of("unknown"), 50)