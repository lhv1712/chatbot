import json

from evennia.accounts.models import AccountDB
from evennia.utils.create import create_account, create_object
from evennia.utils.test_resources import EvenniaTestCase
from typeclasses.characters import Character
from typeclasses.rooms import Room
from typeclasses.worldstate import WorldState


class P07CharacterTest(EvenniaTestCase):
    def setUp(self):
        super().setUp()
        self.client.logout()
        self.account = create_account("hero", email="", password="Hero#2026!")
        self.room = create_object(Room, key="duong-phu", nohome=True)
        self.state = create_object(WorldState, key="world-state", nohome=True)
        self.assertTrue(self.client.login(username="hero", password="Hero#2026!"))

    def _create(self, name, attrs=None, origin="dan-thuong"):
        return self.client.post(
            "/game/api/create",
            data=json.dumps({"name": name, "origin": origin, "attrs": attrs or {}}),
            content_type="application/json",
        )

    def test_create_sets_active(self):
        r = self._create("Hùng", {"atk": 3, "def": 2})
        self.assertEqual(r.status_code, 200, r.content)
        char = Character.objects.get(db_key="Hùng")
        self.assertEqual(self.account.db.active_char_id, char.id)
        state = self.client.get("/game/api/state")
        self.assertEqual(state.json()["char"]["name"], "Hùng")

    def test_duplicate_and_invalid(self):
        self.assertEqual(self._create("Hùng").status_code, 200)
        self.assertEqual(self._create("Hùng").status_code, 400)
        self.assertEqual(self._create("Dũng", {"atk": 9}).status_code, 400)
        self.assertEqual(self._create("Dũng", origin="bad").status_code, 400)

    def test_activate(self):
        self._create("Hùng")
        self._create("Dũng")
        other = Character.objects.get(db_key="Dũng")
        r = self.client.post(
            "/game/api/activate",
            data=json.dumps({"char_id": other.id}),
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.account.db.active_char_id, other.id)