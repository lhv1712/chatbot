"""P02 seed: training dummy + starter item for admin-char (idempotent)."""
from evennia.utils.create import create_object
from typeclasses.characters import Character
from typeclasses.objects import Object

start = Character.objects.filter(db_key="admin-char").first()
if not start:
    raise SystemExit("admin-char missing; run P01 seed first")

north = start.location.contents_get(exclude=start)
north = next((o for o in north if o.db_key == "phong-bac"), None)
if not north:
    from typeclasses.rooms import Room

    north = Room.objects.filter(db_key="phong-bac").first()

dummy = Object.objects.filter(db_key="training-dummy").first()
if not dummy:
    dummy = create_object(
        Object, key="training-dummy", location=north, home=start, nohome=False
    )
    dummy.db.stats = {"hp": 50, "def": 5, "speed": 5, "atk": 5}
    dummy.db.description = "Bù nhìn luyện tập."

starter = "oi-thuong-han-hai"
if starter not in start.inventory:
    start.add_item(starter)
if not start.db.gold:
    start.db.gold = 100
start.save()

print("P02 seed OK: dummy", dummy.id, "starter", starter)