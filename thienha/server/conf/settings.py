r"""
Evennia settings file.

The available options are found in the default settings file found
here:

https://www.evennia.com/docs/latest/Setup/Settings-Default.html

Remember:

Don't copy more from the default file than you actually intend to
change; this will make sure that you don't overload upstream updates
unnecessarily.

When changing a setting requiring a file system path (like
path/to/actual/file.py), use GAME_DIR and EVENNIA_DIR to reference
your game folder and the Evennia library folders respectively. Python
paths (path.to.module) should be given relative to the game's root
folder (typeclasses.foo) whereas paths within the Evennia library
needs to be given explicitly (evennia.foo).

If you want to share your game dir, including its settings, you can
put secret game- or server-specific settings in secret_settings.py.

"""

# Use the defaults from Evennia unless explicitly overridden
from evennia.settings_default import *

######################################################################
# Evennia base server config
######################################################################

# This is the name of your game. Make it catchy!
SERVERNAME = "thienha"

######################################################################
# Localhost-only (P01-T07)
######################################################################
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 4000
WEBSERVER_ENABLED = True
WEBSERVER_HOST = "127.0.0.1"
WEBSERVER_PORT = 4001
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

######################################################################
# AI Game Master (P06)
######################################################################
AI_ENABLED = True
AI_BASE_URL = "http://127.0.0.1:8080"
AI_MODEL = "local"
AI_MAX_TOKENS = 512
AI_TEMPERATURE = 0.3
AI_TIMEOUT = 60
AI_LORA = None

######################################################################
# Local game: no password policy
######################################################################
AUTH_PASSWORD_VALIDATORS = []

######################################################################
# Local websocket URL (webclient)
######################################################################
WEBSOCKET_CLIENT_URL = "ws://127.0.0.1:4002"

######################################################################
# File upload limits for local model (.gguf) uploads
######################################################################
# Default DATA_UPLOAD_MAX_MEMORY_SIZE is 2.5 MiB, which rejects any
# request body larger than that with a 400 before the view runs. Local
# .gguf models are 1–2 GB, so disable the limit entirely.
DATA_UPLOAD_MAX_MEMORY_SIZE = None
# FILE_UPLOAD_MAX_MEMORY_SIZE = 0 forces all uploads to temporary files
# on disk (avoids TypeError comparing int <= None in MemoryFileUploadHandler).
FILE_UPLOAD_MAX_MEMORY_SIZE = 0
FILE_UPLOAD_MAX_NUMBER_FILES = 1000


######################################################################
# Settings given in secret_settings.py override those in this file.
######################################################################
try:
    from server.conf.secret_settings import *
except ImportError:
    print("secret_settings.py file not found or failed to import.")
