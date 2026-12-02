from evennia.utils.create import create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.quests import Quest
from typeclasses.rooms import Room
from typeclasses.worldstate import WorldState


class P05QuestTest(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.room = create_object(Room, key="room", nohome=True)
        self.char = create_object(Character, key="char", location=self.room, home=self.room)
        self.state = create_object(WorldState, key="world-state", nohome=True)

        self.q1 = create_object(Quest, key="q1", nohome=True)
        self.q1.db.stages = [{"order": 1, "objective": {"kind": "talk", "target": "npc-1", "count": 1}}]
        self.q1.db.conditions = [{"kind": "level", "value": 1}]
        self.q1.db.rewards = [{"kind": "exp", "value": 100}, {"kind": "currency", "value": 50}]
        self.q1.db.next = "q2"

        self.q2 = create_object(Quest, key="q2", nohome=True)
        self.q2.db.stages = [{"order": 1, "objective": {"kind": "reach", "target": self.room.id, "count": 1}}]
        self.q2.db.conditions = [{"kind": "quest", "value": "q1"}]

    def test_accept_and_complete_talk(self):
        self.assertTrue(self.q1.is_available(self.char))
        ok, _ = self.char.accept_quest("q1")
        self.assertTrue(ok)
        self.char.progress_quest("talk", "npc-1")
        self.assertEqual(self.char.quest_state("q1")["status"], "completed")
        self.assertEqual(self.char.gold, 50)
        self.assertFalse(self.char.complete_quest("q1"))

    def test_next_unlock(self):
        self.char.accept_quest("q1")
        self.char.progress_quest("talk", "npc-1")
        self.assertTrue(self.q2.is_available(self.char))

    def test_collect_and_reach(self):
        q = create_object(Quest, key="q3", nohome=True)
        q.db.stages = [{"order": 1, "objective": {"kind": "collect", "target": "item-1", "count": 1}}]
        self.char.accept_quest("q3")
        self.char.add_item("item-1")
        self.assertEqual(self.char.quest_state("q3")["status"], "completed")

        q4 = create_object(Quest, key="q4", nohome=True)
        q4.db.stages = [{"order": 1, "objective": {"kind": "reach", "target": self.room.id, "count": 1}}]
        self.char.accept_quest("q4")
        self.char.at_object_location(self.room)
        self.assertEqual(self.char.quest_state("q4")["status"], "completed")

    def test_abandon(self):
        self.char.accept_quest("q1")
        self.assertTrue(self.char.abandon_quest("q1"))
        self.assertEqual(self.char.quest_state("q1")["status"], "abandoned")

    def test_save_reload_and_timeline(self):
        self.char.accept_quest("q1")
        self.char.save()
        reloaded = Character.objects.get(id=self.char.id)
        self.assertIn("q1", reloaded.db.quests)
        self.assertTrue(any(e.get("type") == "quest_accept" for e in self.state.db.world_events))