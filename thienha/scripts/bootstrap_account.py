"""Create the P01 superuser (account #1) without the interactive launcher.

Uses bulk_create to bypass Evennia's at_first_save signal, which needs a
running session handler that is not available outside the server.
"""
import os
import sys

sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "server.conf.settings")

import django

django.setup()

from django.contrib.auth.hashers import make_password
from evennia.accounts.models import AccountDB

PASSWORD = "ThienHaKieuHung2026!"

if not AccountDB.objects.filter(username="admin").exists():
    AccountDB.objects.bulk_create(
        [
            AccountDB(
                username="admin",
                password=make_password(PASSWORD),
                is_staff=True,
                is_superuser=True,
                is_active=True,
            )
        ]
    )
    print("created admin")
else:
    print("admin exists")