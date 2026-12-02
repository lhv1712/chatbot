# P04 — Review dữ liệu canonical/game

## 1. Nguồn
- Pipeline: `chatbot-text/tools` (split → summarize → extract → aggregate → enrich → supplement → build_game_data → validate/audit).
- Validation canonical: **PASS**.
- Audit tổng: **PASS** (errors=0, warnings=0).

## 2. Số liệu
- Quest records: 405 (unique ids: 401; duplicates collapsed: 4).
- Office records: 115 (unique ids: 95; duplicates collapsed: 20).
- Events: 1075 (có provenance: 1075).
- Timeline: 1075.

## 3. Xung đột
- `conflicts.json`: 0 mục (không tự hợp nhất; giữ để duyệt).

## 4. Đánh giá
- Dữ liệu đủ để import quests/ranks/events/timeline.
- Quest objective.target đã được validate theo npc/location/item.
- Office.parent trỏ về group/system hợp lệ.
- Timeline.event_id trỏ về event tồn tại.

## 5. Ghi chú
- Import idempotent theo `db_key`; bản ghi trùng id được gộp (không nhân bản).
- Review này là gating để người dùng duyệt trước P05.