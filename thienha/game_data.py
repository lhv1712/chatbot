"""Load P02 game data (realms, combat, items) from thienha/data/*.json."""
import json
import os

_DIR = os.path.join(os.path.dirname(__file__), "data")


def _load(name):
    with open(os.path.join(_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def realms():
    return _load("progression.json")["realms"]


def base_stats():
    return _load("progression.json")["base_stats"]


def growth():
    return _load("progression.json")["growth"]


def combat():
    return _load("combat.json")


def items():
    return _load("items.json")


def world():
    return _load("world.json")


def npcs():
    return _load("npcs.json")


def factions():
    return _load("factions.json")


def quests():
    return _load("quests.json")


def ranks():
    return _load("ranks.json")


def events():
    return _load("events.json")


def timeline():
    return _load("timeline.json")


def player():
    return _load("player.json")


def recipes():
    return _load("recipes.json")


def loot():
    return _load("loot.json")


def daily():
    return _load("daily.json")