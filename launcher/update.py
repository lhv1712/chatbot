"""Auto-update: manifest, download, verify, stage, apply, rollback."""
import hashlib
import json
import shutil
import urllib.request
import zipfile
from pathlib import Path

from . import paths


def read_manifest(source):
    if source.startswith("file://"):
        return json.loads(Path(source[7:]).read_text(encoding="utf-8"))
    with urllib.request.urlopen(source, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def local_version():
    if paths.VERSION.exists():
        return json.loads(paths.VERSION.read_text(encoding="utf-8")).get("version", "0")
    return "0"


def download(url, dest):
    dest = Path(dest)
    if url.startswith("file://"):
        shutil.copy2(url[7:], dest)
    else:
        with urllib.request.urlopen(url, timeout=120) as r, open(dest, "wb") as f:
            shutil.copyfileobj(r, f)
    return dest


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(path, expected):
    return expected and sha256(path) == expected


def stage(zip_path, staging):
    staging = Path(staging)
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(staging)
    return staging


def apply(staging):
    backup = paths.REPO.parent / (paths.REPO.name + ".old")
    if backup.exists():
        shutil.rmtree(backup)
    paths.REPO.rename(backup)
    Path(staging).rename(paths.REPO)
    return backup


def rollback(backup):
    if Path(backup).exists():
        if paths.REPO.exists():
            shutil.rmtree(paths.REPO)
        Path(backup).rename(paths.REPO)


def write_version(version):
    paths.VERSION.write_text(json.dumps({"version": version}, indent=2), encoding="utf-8")