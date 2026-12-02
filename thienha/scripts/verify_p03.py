"""P03 verify: reachability + NPC placement."""
from typeclasses.characters import Character
from typeclasses.exits import Exit
from typeclasses.rooms import Room

rooms = {r.id: r for r in Room.objects.all()}
start = Room.objects.filter(db_key="duong-phu").first()
seen = set()
stack = [start.id]
while stack:
    rid = stack.pop()
    if rid in seen:
        continue
    seen.add(rid)
    room = rooms.get(rid)
    if not room:
        continue
    for ex in Exit.objects.filter(db_location=room):
        if ex.db_destination_id:
            stack.append(ex.db_destination_id)

npcs = [c for c in Character.objects.all() if c.db.is_npc]
bad = sum(1 for n in npcs if not n.db.location_id or n.db.location_id not in rooms)
print("rooms", len(rooms), "reachable", len(seen), "npcs", len(npcs), "bad_npc_loc", bad)