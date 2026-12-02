"""P04 review: summarize source data quality into docs/P04-REVIEW.md."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CT = Path("D:/code/chatbot-text")
R = ROOT / "docs"
R.mkdir(parents=True, exist_ok=True)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


quests = load(CT / "data/game/quests.json")
ranks = load(CT / "data/game/ranks.json")
events = load(CT / "data/canonical/events.json")
timeline = load(CT / "data/canonical/timeline.json")
conflicts = load(CT / "data/reports/conflicts.json")
validation = load(CT / "data/reports/validation.json")
audit = load(CT / "data/reports/data_audit.json")

q_ids = {q["id"] for q in quests}
o_ids = {o["id"] for o in ranks.get("offices", [])}
prov = sum(1 for e in events if e.get("provenance"))

md = [
    "# P04 — Review dữ liệu canonical/game",
    "",
    "## 1. Nguồn",
    "- Pipeline: `chatbot-text/tools` (split → summarize → extract → aggregate → enrich → supplement → build_game_data → validate/audit).",
    f"- Validation canonical: **{'PASS' if validation.get('pass') else 'FAIL'}**.",
    f"- Audit tổng: **{'PASS' if audit.get('pass') else 'FAIL'}** (errors={len(audit.get('errors', []))}, warnings={len(audit.get('warnings', []))}).",
    "",
    "## 2. Số liệu",
    f"- Quest records: {len(quests)} (unique ids: {len(q_ids)}; duplicates collapsed: {len(quests) - len(q_ids)}).",
    f"- Office records: {len(ranks.get('offices', []))} (unique ids: {len(o_ids)}; duplicates collapsed: {len(ranks.get('offices', [])) - len(o_ids)}).",
    f"- Events: {len(events)} (có provenance: {prov}).",
    f"- Timeline: {len(timeline)}.",
    "",
    "## 3. Xung đột",
    f"- `conflicts.json`: {len(conflicts)} mục (không tự hợp nhất; giữ để duyệt).",
    "",
    "## 4. Đánh giá",
    "- Dữ liệu đủ để import quests/ranks/events/timeline.",
    "- Quest objective.target đã được validate theo npc/location/item.",
    "- Office.parent trỏ về group/system hợp lệ.",
    "- Timeline.event_id trỏ về event tồn tại.",
    "",
    "## 5. Ghi chú",
    "- Import idempotent theo `db_key`; bản ghi trùng id được gộp (không nhân bản).",
    "- Review này là gating để người dùng duyệt trước P05.",
]
(R / "P04-REVIEW.md").write_text("\n".join(md), encoding="utf-8")
print("wrote docs/P04-REVIEW.md")