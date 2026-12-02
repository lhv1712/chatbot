"""Backup/restore SQLite DB + config."""
import shutil
import time
from pathlib import Path

from . import paths


def backup():
    paths.SAVES.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    dest = paths.SAVES / f"db-{stamp}.sqlite3"
    src = paths.db_path()
    if src.exists():
        shutil.copy2(src, dest)
    return dest


def restore(backup_file):
    src = Path(backup_file)
    if not src.exists():
        raise FileNotFoundError(src)
    dst = paths.db_path()
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return dst