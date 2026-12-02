"""P03 import: factions, locations, NPCs, exits (idempotent)."""
from evennia.utils.create import create_object
from typeclasses.characters import Character
from typeclasses.exits import Exit
from typeclasses.factions import Faction
from typeclasses.rooms import Room

import game_data

# 1. factions
for f in game_data.factions():
    if Faction.objects.filter(db_key=f["id"]).exists():
        continue
    obj = create_object(Faction, key=f["id"], nohome=True)
    obj.db.faction_name = f.get("name", f["id"])
    obj.db.leader_id = f.get("leader_id")
    obj.db.region_id = f.get("region_id")
    obj.db.description = f.get("description", "")

# 2. locations
world = game_data.world()
start_id = world.get("start_location", "duong-phu")
for loc in world["locations"]:
    if Room.objects.filter(db_key=loc["id"]).exists():
        continue
    room = create_object(Room, key=loc["id"], nohome=True)
    room.db.region_id = loc.get("region_id")
    room.db.description = loc.get("description", "")
    room.db.npc_ids = loc.get("npc_ids", [])
    room.db.item_ids = loc.get("item_ids", [])

start = Room.objects.filter(db_key=start_id).first()
if not start:
    raise SystemExit("start room missing after import")

# 3. NPCs
for n in game_data.npcs():
    if Character.objects.filter(db_key=n["id"]).exists():
        continue
    loc = Room.objects.filter(db_key=n.get("location_id")).first() or start
    npc = create_object(Character, key=n["id"], location=loc, home=start)
    npc.db.is_npc = True
    npc.db.faction_id = n.get("faction_id")
    npc.db.location_id = loc.id
    npc.db.personality = n.get("personality", [])
    npc.db.traits = n.get("traits", [])
    stats = dict(n.get("stats") or {})
    stats.setdefault("max_hp", stats.get("hp", 100))
    npc.db.stats = stats
    npc.db.dialogue = n.get("dialogue", {})
    npc.db.quest_ids = n.get("quest_ids", [])
    npc.locks.add("puppet:false()")

# 4. exits
for loc in world["locations"]:
    room = Room.objects.filter(db_key=loc["id"]).first()
    if not room:
        continue
    for ex in loc.get("exits", []):
        dest = Room.objects.filter(db_key=ex["to"]).first()
        if not dest:
            continue
        existing = Exit.objects.filter(db_key=ex["direction"], db_location=room).first()
        if existing:
            if not existing.db_destination_id and dest:
                existing.db_destination_id = dest.id
                existing.save()
            continue
        obj = create_object(Exit, key=ex["direction"], location=room, home=start)
        obj.db_destination_id = dest.id
        obj.save()

npc_count = sum(1 for c in Character.objects.all() if c.db.is_npc)
print(
    "P03 import OK: rooms",
    Room.objects.count(),
    "npcs",
    npc_count,
    "factions",
    Faction.objects.count(),
)