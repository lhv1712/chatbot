# P03 — World Engine: Kết quả kiểm thử

**Ngày:** 02/12/2026

## 1. Import

- `scripts/import_p03.py` (idempotent):
  - 15 Faction typeclass.
  - 330 Room (327 world + 3 P01 test rooms).
  - 365 NPC Character (`db.is_npc=True`), đặt đúng `location_id`, gán faction/stats/personality/traits/dialogue.
  - 1024 Exit (direction,to) + repair destination.
- Output: `P03 import OK: rooms 330 npcs 365 factions 15`.

## 2. World state

- `WorldState` singleton `world-state`: `db.day=1`, `db.events=[]`.
- `scripts/seed_p03.py`: tạo WorldState, đặt `admin-char` vào `duong-phu`.

## 3. Navigation

- `map` liệt kê exits từ `Exit.objects.filter(db_location=room)`.
- Reachability BFS từ `duong-phu`: **327/330** (3 phòng test P01 không nối).

## 4. Commands

`map`, `world time`, `world advance [n]`, `world log`.

## 5. Test

- `evennia test --settings settings.py .` → **9 tests OK** (navigation, NPC/faction, world time/event, P02, P01).
- `pytest` → **1 passed**.

## 6. Kết luận

P03 PASS: world/NPC/faction import, map navigation, world time/event. 3 phòng P01 tách riêng (không ảnh hưởng world chính). Chưa quest (P05), AI (P06).