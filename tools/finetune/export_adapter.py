"""Export LoRA adapter marker for ai_server.ps1 --lora."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "data" / "finetune" / "lora"
CFG = ROOT / "thienha" / "data" / "models.json"


def main():
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    cfg["lora"] = str(OUT) if OUT.exists() else None
    CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("models.json lora =", cfg["lora"])


if __name__ == "__main__":
    main()