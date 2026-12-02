from evennia.utils.create import create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.offices import Office
from typeclasses.quests import Quest
from typeclasses.worldstate import WorldState


class P04ImporterTest(EvenniaTestCase):
    def test_quest_fields(self):
        q = create_object(Quest, key="q-1", nohome=True)
        q.db.quest_type = "main"
        q.db.level = 2
        q.db.stages = [{"order": 1, "objective": {"kind": "talk", "target": "npc-1", "count": 1}}]
        q.db.conditions = [{"kind": "level", "value": 2}]
        q.db.rewards = [{"kind": "exp", "value": 100}]
        self.assertEqual(q.db.stages[0]["objective"]["kind"], "talk")
        self.assertEqual(q.db.rewards[0]["value"], 100)

    def test_office_parent(self):
        parent = create_object(Office, key="group-1", nohome=True)
        child = create_object(Office, key="office-1", nohome=True)
        child.db.parent = parent.id
        child.db.rank = "Chánh nhất phẩm"
        self.assertEqual(child.db.parent, parent.id)
        self.assertTrue(Office.objects.filter(id=child.db.parent).exists())

    def test_world_timeline(self):
        state = create_object(WorldState, key="world-state", nohome=True)
        state.db.timeline = [{"order": 1, "event_id": "e-1", "chapter_id": 1, "volume": 1}]
        state.db.world_events = [{"id": "e-1", "title": "Sự kiện", "provenance": []}]
        self.assertEqual(len(state.db.timeline), 1)
        self.assertEqual(state.db.world_events[0]["id"], "e-1")