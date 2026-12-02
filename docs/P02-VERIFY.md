# P02 — Game Engine: Kết quả kiểm thử

**Ngày:** 02/12/2026

## 1. State (typeclass + attributes)

`Character.db`: `stats`, `realm`, `exp`, `gold`, `inventory`, `equipment`, `traits`, `combat`.
`Item.db`: `item_type`, `item_stats`, `price`, `rarity`, `description`.

## 2. Import & seed

- `scripts/import_p02.py`: nạp 20 item catalog (idempotent) + init `admin-char` gold 100.
- `scripts/seed_p02.py`: tạo `training-dummy` (hp 50, def 5, speed 5) tại `phong-bac`; starter `oi-thuong-han-hai`.
- Output: `P02 import OK: items 20 char True`; `P02 seed OK: dummy 29 starter oi-thuong-han-hai`.

## 3. Commands

`status`, `inventory`, `equip`, `unequip`, `buy`, `sell`, `attack`, `skill` — đăng ký trong `CharacterCmdSet`.

## 4. Smoke

```
stats {'hp':100,'atk':18,'def':8,'speed':10,'max_hp':100,...}
round 1: hit=True crit=False dmg=16
round 2: hit=False crit=False dmg=0
round 3: hit=False crit=False dmg=0
combat active dummy_hp 34
```

Deterministic: cùng seed + round → cùng log.

## 5. Test

- `evennia test --settings settings.py .` → **Ran 6 tests, OK** (initial state, buy/equip/sell, progression, deterministic combat, save/reload, localhost settings).
- `pytest` (repo root) → **1 passed**.

## 6. Kết luận

P02 PASS: stats/attributes, cultivation, deterministic combat, inventory/equipment, gold/trading, save/load. Chưa world/NPC/quest (P03/P05), chưa AI (P06).