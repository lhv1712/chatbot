"""Build LoRA instruction dataset from canonical events/quests."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
CT = Path("D:/code/chatbot-text")
OUT = ROOT / "data" / "finetune"
OUT.mkdir(parents=True, exist_ok=True)


def main():
    events = json.loads((CT / "data/canonical/events.json").read_text(encoding="utf-8"))
    rows = []
    for e in events:
        summary = (e.get("summary") or "").strip()
        if not summary:
            continue
        rows.append(
            {
                "instruction": "Tóm tắt sự kiện trong game.",
                "input": e.get("title", ""),
                "output": summary,
            }
        )
    with open(OUT / "dataset.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("wrote", OUT / "dataset.jsonl", len(rows))


if __name__ == "__main__":
    main()