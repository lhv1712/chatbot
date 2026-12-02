import json

from django.test import override_settings
from evennia.utils.create import create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.quests import Quest
from typeclasses.rooms import Room

from ai import fallback, gateway, memory, rag, validate


class FakeClient:
    def __init__(self, reply):
        self.reply = reply

    def available(self):
        return True

    def complete(self, system, user, max_tokens=None, temperature=None):
        return self.reply


class P06AITest(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.room = create_object(Room, key="room", nohome=True)
        self.char = create_object(Character, key="char", location=self.room, home=self.room)
        self.npc = create_object(Character, key="npc", location=self.room, home=self.room)
        self.npc.db.personality = ["thân thiện"]
        self.npc.db.dialogue = {"greeting": "Chào"}

    def test_rag(self):
        results = rag.search("Dương phủ", 3)
        self.assertIsInstance(results, list)

    def test_memory(self):
        memory.add_turn(self.char, "player", "hi")
        self.assertEqual(len(memory.get_memory(self.char)["short"]), 1)
        memory.add_fact(self.char, "fact-1")
        self.assertIn("fact-1", memory.get_memory(self.char)["facts"])

    def test_validate_json(self):
        self.assertEqual(validate.extract_json('{"a":1}')["a"], 1)
        self.assertIsNone(validate.extract_json("not json"))

    @override_settings(AI_ENABLED=False)
    def test_dialogue_fallback(self):
        self.assertEqual(gateway.generate_dialogue(self.char, self.npc, "hi"), fallback.dialogue(self.npc, "hi"))

    @override_settings(AI_ENABLED=True)
    def test_dialogue_llm(self):
        gateway._client = FakeClient(json.dumps({"reply": "Xin chào"}, ensure_ascii=False))
        self.assertEqual(gateway.generate_dialogue(self.char, self.npc, "hi"), "Xin chào")

    @override_settings(AI_ENABLED=True)
    def test_propose_quest(self):
        payload = {
            "title": "Quest AI",
            "type": "side",
            "level": 1,
            "stages": [{"description": "đi", "objective": {"kind": "reach", "target": self.room.id, "count": 1}}],
            "rewards": [{"kind": "exp", "value": 10}],
        }
        gateway._client = FakeClient(json.dumps(payload))
        qid = gateway.propose_quest(self.char)
        self.assertIsNotNone(qid)
        self.assertTrue(Quest.objects.filter(db_key=qid).exists())

    @override_settings(AI_ENABLED=True)
    def test_propose_quest_invalid(self):
        gateway._client = FakeClient(json.dumps({"title": "x", "stages": []}))
        self.assertIsNone(gateway.propose_quest(self.char))