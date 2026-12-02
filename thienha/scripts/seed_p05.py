"""P05 seed: ensure admin-char can see starter quests."""
from typeclasses.characters import Character
from typeclasses.worldstate import get_world_state

char = Character.objects.filter(db_key="admin-char").first()
if not char:
    raise SystemExit("admin-char missing")
if char.db.quests is None:
    char.db.quests = {}
if char.db.flags is None:
    char.db.flags = {}
char.save()
if not get_world_state():
    raise SystemExit("world-state missing; run P03 seed")
print("P05 seed OK: available quests", len(char.available_quests()))