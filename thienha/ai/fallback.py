"""Template fallbacks when AI is unavailable."""

import random


def dialogue(npc, text):
    greeting = (npc.db.dialogue or {}).get("greeting", "...")
    return greeting


def narrative(char):
    return f"{char.location.key if char.location else 'Một nơi nào đó'} yên tĩnh, gió nhẹ."


def quest(char):
    return None