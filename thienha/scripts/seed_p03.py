"""P03 seed: WorldState + place admin-char in start room (idempotent)."""
from evennia.utils.create import create_object
from typeclasses.characters import Character
from typeclasses.rooms import Room
from typeclasses.worldstate import WorldState, get_world_state

start = Room.objects.filter(db_key="duong-phu").first()
if not start:
    raise SystemExit("duong-phu missing; run import_p03 first")

state = get_world_state()
if not state:
    state = create_object(WorldState, key="world-state", nohome=True)
    state.db.day = 1
    state.db.events = []

char = Character.objects.filter(db_key="admin-char").first()
if char:
    char.location = start
    char.db_home = start
    char.save()

print("P03 seed OK: day", state.db.day, "admin at", start.key)