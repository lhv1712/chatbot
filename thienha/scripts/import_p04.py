"""P04 import: quests, offices, timeline/world events (idempotent)."""
from evennia.utils.create import create_object
from typeclasses.offices import Office
from typeclasses.quests import Quest
from typeclasses.worldstate import get_world_state

import game_data

# 1. quests
for q in game_data.quests():
    if Quest.objects.filter(db_key=q["id"]).exists():
        continue
    obj = create_object(Quest, key=q["id"], nohome=True)
    obj.db.quest_type = q.get("type", "side")
    obj.db.level = q.get("level", 1)
    obj.db.stages = q.get("stages", [])
    obj.db.conditions = q.get("conditions", [])
    obj.db.rewards = q.get("rewards", [])
    obj.db.next = q.get("next")
    obj.db.source = q.get("source", "canonical")

# 2. offices
for o in game_data.ranks().get("offices", []):
    if Office.objects.filter(db_key=o["id"]).exists():
        continue
    obj = create_object(Office, key=o["id"], nohome=True)
    obj.db.office_name = o.get("name", o["id"])
    obj.db.category = o.get("type", "civil")
    obj.db.rank = o.get("rank")
    obj.db.quantity = o.get("quantity")
    obj.db.note = o.get("note")
    obj.db.parent = o.get("parent")
    obj.db.duties = o.get("duties", "")

# 3. world state timeline + events
state = get_world_state()
if state:
    state.db.timeline = game_data.timeline()
    state.db.world_events = game_data.events()
    state.save()

print(
    "P04 import OK: quests",
    Quest.objects.count(),
    "offices",
    Office.objects.count(),
    "timeline",
    len(state.db.timeline) if state else 0,
    "events",
    len(state.db.world_events) if state else 0,
)