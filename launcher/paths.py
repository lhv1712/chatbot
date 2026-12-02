"""Path discovery for the launcher (portable / install dir)."""
import subprocess
import sys
from pathlib import Path

DEV_REPO = Path(__file__).resolve().parent.parent
FROZEN = getattr(sys, "frozen", False)
INSTALL = Path(sys.executable).resolve().parent if FROZEN else DEV_REPO
REPO = INSTALL
GAME = INSTALL / "thienha"
VENV = INSTALL / ".venv"
VENV_PY = VENV / "Scripts" / "python.exe"
EVENNIA = VENV / "Scripts" / "evennia.exe"
MODELS = INSTALL / "models"
LLAMA_DIR = INSTALL / "runtime" / "llama"
LLAMA = LLAMA_DIR / "llama-server.exe"
LOGS = GAME / "server" / "logs"
SAVES = INSTALL / "Saves"
CONFIG = INSTALL / "Config" / "launcher.json"
VERSION = INSTALL / "version.json"


def db_path():
    code = (
        "import os,django;os.environ['DJANGO_SETTINGS_MODULE']='server.conf.settings';"
        "django.setup();from django.conf import settings;"
        "print(settings.DATABASES['default']['NAME'])"
    )
    try:
        out = subprocess.check_output([str(VENV_PY), "-c", code], cwd=str(GAME), text=True)
        p = Path(out.strip())
        return p if p.is_absolute() else (GAME / p)
    except Exception:
        return GAME / "game" / "db.sqlite3"