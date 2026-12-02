"""Launcher config load/save."""
import json

from . import paths

DEFAULTS = {
    "model": "",
    "lora": "",
    "llama_dir": "",
    "mode": "auto",
    "threads": 0,
    "context": 16384,
    "update_url": "",
    "game_url": "http://127.0.0.1:4001/game/",
}


def load():
    cfg = dict(DEFAULTS)
    if paths.CONFIG.exists():
        try:
            cfg.update(json.loads(paths.CONFIG.read_text(encoding="utf-8")))
        except Exception:
            pass
    return cfg


def save(cfg):
    paths.CONFIG.parent.mkdir(parents=True, exist_ok=True)
    paths.CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")