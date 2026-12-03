"""Path discovery for the launcher (portable / install dir)."""
import subprocess
import sys
from pathlib import Path

DEV_REPO = Path(__file__).resolve().parent.parent
FROZEN = getattr(sys, "frozen", False)
INSTALL = Path(sys.executable).resolve().parent if FROZEN else DEV_REPO
REPO = INSTALL
GAME = INSTALL / "thienha"

# Three runtime layouts:
#   dev      -> <repo>/.venv (created by `python -m venv .venv`)
#   portable -> <repo>/python (bundled, relocatable CPython + pip deps)
#   frozen   -> PyInstaller bundle (GUI only; Evennia needs a real Python)
PORTABLE_PY = INSTALL / "python" / "python.exe"
if FROZEN:
    VENV = INSTALL / ".venv"
    PY = Path(sys.executable)
elif PORTABLE_PY.exists():
    VENV = INSTALL / "python"
    PY = PORTABLE_PY
else:
    VENV = INSTALL / ".venv"
    PY = VENV / "Scripts" / "python.exe"
VENV_PY = PY
EVENNIA = VENV / "Scripts" / "evennia.exe"
MODELS = INSTALL / "models"
LLAMA_DIR = INSTALL / "runtime" / "llama"
LLAMA = LLAMA_DIR / "llama-server.exe"
LOGS = GAME / "server" / "logs"
SAVES = INSTALL / "Saves"
CONFIG = INSTALL / "Config" / "launcher.json"
VERSION = INSTALL / "version.json"


def evennia_cmd():
    """Command prefix to invoke the Evennia CLI (dev or portable).

    Uses `python -m evennia` so it works from a relocatable embeddable
    runtime (cwd is added to sys.path) and avoids console-script wrappers.
    """
    return [str(PY), "-m", "evennia"]


def db_path():
    code = (
        "import os,django;os.environ['DJANGO_SETTINGS_MODULE']='server.conf.settings';"
        "django.setup();from django.conf import settings;"
        "print(settings.DATABASES['default']['NAME'])"
    )
    try:
        out = subprocess.check_output([str(PY), "-c", code], cwd=str(GAME), text=True)
        p = Path(out.strip())
        return p if p.is_absolute() else (GAME / p)
    except Exception:
        return GAME / "game" / "db.sqlite3"