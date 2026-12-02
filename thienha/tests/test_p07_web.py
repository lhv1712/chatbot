from evennia.accounts.models import AccountDB
from evennia.utils.create import create_account, create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.rooms import Room


class P07WebTest(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.client.logout()
        if not AccountDB.objects.filter(username="guest").exists():
            guest = create_account("guest", email="", password="Guest#2026!")
        else:
            guest = AccountDB.objects.get(username="guest")
        room = create_object(Room, key="guest-room", nohome=True)
        char = create_object(Character, key="guest-char", location=room, home=room)
        char.account = guest
        char.save()

    def test_guest_auto_login(self):
        r = self.client.get("/game/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get("/game/api/state").status_code, 200)

    def test_login_is_passwordless(self):
        r = self.client.get("/auth/login/")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r.url, "/game/")
        self.assertEqual(self.client.get("/game/api/state").status_code, 200)

    def test_state_api_with_puppet(self):
        account = create_account("webuser", email="", password="WebPass123!")
        room = create_object(Room, key="room", nohome=True)
        char = create_object(Character, key="char", location=room, home=room)
        char.account = account
        char.save()

        self.assertTrue(self.client.login(username="webuser", password="WebPass123!"))
        r = self.client.get("/game/api/state")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("char", data)
        self.assertIn("exits", data)
        self.assertIn("inventory", data)