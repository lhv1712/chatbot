"""Create a guest account + puppet for testing (idempotent)."""
from evennia.accounts.models import AccountDB
from evennia.utils.create import create_account, create_object
from typeclasses.characters import Character
from typeclasses.rooms import Room

account = AccountDB.objects.filter(username="guest").first()
if not account:
    account = create_account("guest", email="", password="Guest#2026!")

start = Room.objects.filter(db_key="duong-phu").first()
char = Character.objects.filter(db_key="guest-char").first()
if not char:
    char = create_object(Character, key="guest-char", location=start, home=start)
char.account = account
char.location = start
char.save()

print("guest ready:", account.username, "char", char.db_key)