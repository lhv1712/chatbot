"""P05 manual smoke: list/accept a quest."""
from typeclasses.characters import Character

char = Character.objects.filter(db_key="admin-char").first()
qs = char.available_quests()
print("available", len(qs))
if qs:
    qid = qs[0].db_key
    print("accept", char.accept_quest(qid))
    print("state", char.quest_state(qid))