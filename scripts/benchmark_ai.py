"""P06 benchmark: 10 prompts, latency + success. Writes docs/P06-BENCHMARK.md."""
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
DOCS.mkdir(parents=True, exist_ok=True)

BASE = "http://127.0.0.1:8080"
PROMPTS = [
    "Chào NPC Dương Tố",
    "Mô tả cảnh Dương phủ",
    "Đề xuất một quest phụ",
    "Giải thích cảnh giới Luyện Khí",
    "Nói chuyện với Dương Tích Thiện",
    "Mô tả chợ Kinh Thành",
    "Đề xuất quest chiến đấu",
    "Tóm tắt sự kiện gần nhất",
    "Hỏi về faction Đường",
    "Mô tả phòng Bắc Sơn",
]


def call(prompt):
    payload = {
        "model": "local",
        "messages": [
            {"role": "system", "content": "Bạn là trợ lý game. Trả lời ngắn."},
            {"role": "user", "content": prompt},
        ],
        "max_tokens": 200,
        "temperature": 0.3,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BASE + "/v1/chat/completions",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        obj = json.loads(resp.read().decode("utf-8"))
    return obj["choices"][0]["message"]["content"]


def main():
    rows = []
    for p in PROMPTS:
        t0 = time.time()
        try:
            out = call(p)
            ok = bool(out and out.strip())
            ms = int((time.time() - t0) * 1000)
        except Exception as e:
            out, ok, ms = f"ERR {e}", False, int((time.time() - t0) * 1000)
        rows.append((p, ok, ms, out[:80]))
    lines = ["# P06 — Benchmark AI", "", "| Prompt | OK | ms | Output |", "|---|---|---|---|"]
    for p, ok, ms, out in rows:
        lines.append(f"| {p} | {ok} | {ms} | {out} |")
    avg = sum(r[2] for r in rows) / max(1, len(rows))
    lines += ["", f"- Success: {sum(1 for r in rows if r[1])}/{len(rows)}", f"- Avg latency: {avg:.0f} ms"]
    (DOCS / "P06-BENCHMARK.md").write_text("\n".join(lines), encoding="utf-8")
    print("wrote docs/P06-BENCHMARK.md")


if __name__ == "__main__":
    main()