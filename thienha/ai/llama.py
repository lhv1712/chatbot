"""Web-owned local llama.cpp runner (no launcher dependency)."""

import json
import subprocess
import urllib.request
from pathlib import Path

INSTALL = Path(__file__).resolve().parents[2]
LLAMA_DIR = INSTALL / "runtime" / "llama"
LLAMA = LLAMA_DIR / "llama-server.exe"
MODELS = INSTALL / "models"
CONFIG = Path(__file__).resolve().parent.parent / "data" / "llama.json"

DEFAULTS = {"model": "", "threads": 0, "context": 16384, "ngl": 0, "pid": None}


def load():
    cfg = dict(DEFAULTS)
    try:
        with open(CONFIG, encoding="utf-8") as f:
            cfg.update(json.load(f))
    except Exception:
        pass
    return cfg


def save(cfg):
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def list_models():
    if not MODELS.exists():
        return []
    return sorted(p.name for p in MODELS.glob("*.gguf"))


def _llama_exe():
    return LLAMA if LLAMA.exists() else (LLAMA_DIR / "llama-server.exe")


def health(timeout=2):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=timeout) as r:
            return r.status < 500
    except Exception:
        return False


def is_ready():
    return health()


def start(cfg=None):
    cfg = cfg or load()
    llama = _llama_exe()
    if not llama.exists():
        raise FileNotFoundError(str(llama))
    model = cfg.get("model") or ""
    if not model or not Path(model).exists():
        raise FileNotFoundError(model)
    if health():
        return None
    args = [
        str(llama),
        "-m",
        model,
        "--host",
        "127.0.0.1",
        "--port",
        "8080",
        "-c",
        str(cfg.get("context", 16384)),
        "-ngl",
        str(cfg.get("ngl", 0)),
    ]
    if cfg.get("threads"):
        args += ["--threads", str(cfg["threads"])]
    flags = 0
    if hasattr(subprocess, "CREATE_NO_WINDOW"):
        flags |= subprocess.CREATE_NO_WINDOW
    try:
        proc = subprocess.Popen(
            args, cwd=str(MODELS), creationflags=flags, start_new_session=True
        )
    except OSError:
        proc = subprocess.Popen(args, cwd=str(MODELS))
    cfg["pid"] = proc.pid
    save(cfg)
    return proc


def stop():
    cfg = load()
    pid = cfg.get("pid")
    stopped = False
    if pid:
        try:
            subprocess.run(
                ["taskkill", "/PID", str(pid), "/T", "/F"],
                capture_output=True,
                check=False,
            )
            stopped = True
        except Exception:
            pass
    cfg["pid"] = None
    save(cfg)
    return stopped


def status():
    cfg = load()
    running = health()
    return {
        "running": running,
        "ready": running,
        "model": cfg.get("model", ""),
        "pid": cfg.get("pid"),
        "models": list_models(),
        "config": {
            "model": cfg.get("model", ""),
            "threads": cfg.get("threads", 0),
            "context": cfg.get("context", 16384),
        },
    }