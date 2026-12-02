"""P01 seed: 3 rooms + exits + test character (idempotent)."""
from django.conf import settings
from evennia.utils.create import create_object
from typeclasses.rooms import Room
from typeclasses.exits import Exit
from typeclasses.characters import Character
from evennia.accounts.models import AccountDB


def room(key):
    obj = Room.objects.filter(db_key=key).first()
    if obj:
        return obj
    return create_object(Room, key=key, nohome=True)


start = room("duong-phu-test")
north = room("phong-bac")
south = room("phong-dong")

# make the start room its own home and the server default home
if start.db_home is None:
    start.db_home = start
    start.save()
settings.DEFAULT_HOME = start

if not Exit.objects.filter(db_key="north", db_location=start).exists():
    create_object(Exit, key="north", location=start, home=start, destination=north)
if not Exit.objects.filter(db_key="south", db_location=north).exists():
    create_object(Exit, key="south", location=north, home=start, destination=start)
if not Exit.objects.filter(db_key="east", db_location=start).exists():
    create_object(Exit, key="east", location=start, home=start, destination=south)
if not Exit.objects.filter(db_key="west", db_location=south).exists():
    create_object(Exit, key="west", location=south, home=start, destination=start)

account = AccountDB.objects.filter(username="admin").first()
char = Character.objects.filter(db_key="admin-char").first()
if not char:
    char = create_object(Character, key="admin-char", location=start, home=start)
    char.account = account
char.location = start
char.save()

print("P01 seed OK:", start.key, north.key, south.key, account.username)