"""Template fallbacks when AI is unavailable."""

import random


def dialogue(npc, text):
    data = npc.db.dialogue or {}
    greeting = data.get("greeting", "...")
    topics = data.get("topics") or []
    if topics:
        return greeting + " " + random.choice(topics).get("text", "")
    return greeting


def narrative(char):
    return f"{char.location.key if char.location else 'Một nơi nào đó'} yên tĩnh, gió nhẹ."


def quest(char):
    return None