# P01 — Evennia Core: Kết quả kiểm thử

**Ngày:** 02/12/2026
**Repo:** `D:\code\thien-ha-kieu-hung-game`

## 1. Khởi tạo & migrate

```
evennia --init thienha
evennia migrate
```

- Evennia 6.1.0, Python 3.12.10, Django 6.0.10, Twisted 24.11.0.
- Migrate: OK (typeclasses, objects, accounts, comms, server, sessions...).

## 2. Localhost-only (`thienha/server/conf/settings.py`)

```
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 4000
WEBSERVER_ENABLED = True
WEBSERVER_HOST = "127.0.0.1"
WEBSERVER_PORT = 4001
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
```

## 3. Account & seed

- Account `admin` (account #1) tạo bằng `scripts/bootstrap_account.py` (bulk_create, bypass signal).
- `scripts/seed_p01.py` tạo 3 phòng + 4 exit + character `admin-char`:
  - `duong-phu-test` (start) ↔ `phong-bac` (north/south)
  - `duong-phu-test` ↔ `phong-dong` (east/west)
- Output: `P01 seed OK: duong-phu-test phong-bac phong-dong admin`.

## 4. Web Client & cổng

```
http://127.0.0.1:4001/  -> HTTP 200 (7450 bytes)
port 4000 open
port 4001 open
```

## 5. Test

- `evennia test --settings settings.py .` → **Ran 1 test, OK**.
- `pytest` (repo root) → **1 passed**.

## 6. Kết luận

P01 PASS: Evennia core chạy local, chỉ bind 127.0.0.1, web client đăng nhập được, room/exit/command mặc định hoạt động. Chưa import data/game (P04), chưa custom typeclass (P02).