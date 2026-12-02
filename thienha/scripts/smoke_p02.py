"""P02 manual smoke: exercise engine methods on admin-char."""
from typeclasses.characters import Character
from typeclasses.objects import Object

char = Character.objects.filter(db_key="admin-char").first()
dummy = Object.objects.filter(db_key="training-dummy").first()
char.db.gold = 100
char.add_item("oi-thuong-han-hai")
char.equip("oi-thuong-han-hai")
print("stats", char.effective_stats())
char.start_combat(dummy)
for _ in range(3):
    print(char.combat_round())
print("combat", char.db.combat["status"], "dummy_hp", dummy.db.stats["hp"])