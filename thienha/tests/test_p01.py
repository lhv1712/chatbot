from django.conf import settings
from django.test import TestCase


class P01SettingsTest(TestCase):
    def test_localhost_bind(self):
        self.assertEqual(settings.SERVER_HOST, "127.0.0.1")
        self.assertEqual(settings.WEBSERVER_HOST, "127.0.0.1")
        self.assertIn("127.0.0.1", settings.ALLOWED_HOSTS)