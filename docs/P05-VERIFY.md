# P05 — Quest Engine & Timeline: Kết quả

**Ngày:** 02/12/2026

## 1. State

- `Character.db.quests = {quest_id: {status, stage, counts, accepted_day}}`.
- `Character.db.flags`.
- `WorldState.db.world_events[]` ghi quest accept/complete/abandon với `day`.

## 2. Objective handlers

- `talk`: `talk <npc>` → progress.
- `kill`: combat win → progress.
- `collect`: `add_item` → progress.
- `reach`: `at_object_location` → progress.

## 3. Commands

`quest`, `quest accept <id>`, `quest abandon <id>`, `talk <npc>`.

## 4. Seed & smoke

- `scripts/seed_p05.py`: admin-char quests/flags init.
- `scripts/smoke_p05.py`: available quests **401**; accept OK.

## 5. Test

- `evennia test --settings settings.py .` → **17 tests OK** (accept, talk/collect/reach, rewards once, next unlock, abandon, save/reload, timeline).
- `pytest` → **1 passed**.

## 6. Kết luận

P05 PASS: quest state machine, objective handlers, rewards, next unlock, timeline events. Chưa AI quest generator (P06), UI (P07).