from evennia.utils.create import create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.exits import Exit
from typeclasses.factions import Faction
from typeclasses.rooms import Room
from typeclasses.worldstate import WorldState


class P03WorldTest(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.start = create_object(Room, key="start", nohome=True)
        self.north = create_object(Room, key="north", nohome=True)
        create_object(Exit, key="north", location=self.start, home=self.start, destination=self.north)
        create_object(Exit, key="south", location=self.north, home=self.start, destination=self.start)
        self.faction = create_object(Faction, key="faction-1", nohome=True)
        self.faction.db.faction_name = "Test Faction"
        self.npc = create_object(Character, key="npc-1", location=self.start, home=self.start)
        self.npc.db.is_npc = True
        self.npc.db.faction_id = "faction-1"
        self.state = create_object(WorldState, key="world-state", nohome=True)

    def test_navigation_reachable(self):
        from typeclasses.exits import Exit

        self.assertEqual(len(Exit.objects.filter(db_location=self.start)), 1)
        exit_obj = Exit.objects.filter(db_location=self.start).first()
        self.assertEqual(exit_obj.db_destination_id, self.north.id)

    def test_npc_faction(self):
        self.assertTrue(self.npc.db.is_npc)
        self.assertEqual(self.npc.db.faction_id, "faction-1")
        self.assertTrue(Faction.objects.filter(db_key=self.npc.db.faction_id).exists())

    def test_world_time_event(self):
        self.assertEqual(self.state.db.day, 1)
        self.state.db.day = 2
        self.state.db.events = [{"day": 2, "type": "time", "message": "advance 1"}]
        self.assertEqual(self.state.db.events[0]["day"], 2)