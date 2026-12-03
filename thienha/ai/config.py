"""Server-side AI API configuration (data/ai_api.json)."""

import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent / "data" / "ai_api.json"

DEFAULTS = {
    "mode": "local",  # "local" | "api"
    "provider": "groq",
    "api_key": "",
    "model": "",
    "base_url": "",
}


def load():
    cfg = dict(DEFAULTS)
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            cfg.update({k: data.get(k, cfg[k]) for k in cfg})
    except Exception:
        pass
    return cfg


def save(cfg):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG_PATH.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    tmp.replace(CONFIG_PATH)