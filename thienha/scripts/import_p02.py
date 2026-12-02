"""P02 import: items catalog + character init (idempotent)."""
from evennia.accounts.models import AccountDB
from evennia.utils.create import create_object
from typeclasses.characters import Character
from typeclasses.items import Item

import game_data

for data in game_data.items():
    if Item.objects.filter(db_key=data["id"]).exists():
        continue
    item = create_object(
        Item,
        key=data["id"],
        nohome=True,
    )
    item.db.item_type = data.get("type", "misc")
    item.db.item_stats = data.get("stats", {})
    item.db.price = data.get("price", 0)
    item.db.rarity = data.get("rarity", "common")
    item.db.description = data.get("description", "")

account = AccountDB.objects.filter(username="admin").first()
char = Character.objects.filter(db_key="admin-char").first()
if char:
    if not char.db.stats:
        char.db.stats = char._base_stats()
    if not char.db.gold:
        char.db.gold = 100
    char.save()

print("P02 import OK: items", Item.objects.count(), "char", bool(char))