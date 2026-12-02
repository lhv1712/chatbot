# ARCHITECTURE — Thiên Hạ Kiêu Hùng

**Phiên bản:** 0.1 (P00)
**Ngày:** 02/12/2026
**Repo:** `D:\code\thien-ha-kieu-hung-game`

## 1. Mục tiêu

Game RPG kể chuyện thế giới mở, một người chơi, chạy local trên Windows 10/11 64-bit, offline sau lần cài đầu. Evennia là game server; AI local chỉ hỗ trợ kể chuyện/hội thoại, không thay đổi trạng thái game.

## 2. Quyết định kiến trúc

| Hạng mục | Chốt |
|---|---|
| Game server | Evennia **6.1.0** |
| Database | SQLite qua Django ORM/Evennia |
| Ngôn ngữ | Python **3.12** |
| AI runtime | llama.cpp `llama-server` |
| Model | Qwen2.5-1.5B-Instruct Q4_K_M (dự phòng Qwen3-0.6B) |
| AI API | OpenAI-compatible, bind `127.0.0.1:8080` |
| Launcher | PySide6 **6.12.1** |
| Web Client | Evennia web + frontend RPG riêng |
| Save | `%LOCALAPPDATA%\ThienHaKieuHung\Saves` |
| Nguồn dữ liệu | `chatbot-text/data/game/*.json` |

## 3. Sơ đồ

```
PySide6 Launcher
   | start/stop, health, hardware, model
   v
llama-server (127.0.0.1:8080) <---- AI Gateway (prompt/RAG/validate)
   ^
   |
Evennia Server (127.0.0.1:4000/4001) <---- Local Web Client (browser)
   |
SQLite (Evennia ORM)
   ^
   | import
chatbot-text/data/game + data/canonical
```

## 4. Trách nhiệm

| Thành phần | Trách nhiệm |
|---|---|
| Launcher | Kiểm tra môi trường, chạy/dừng dịch vụ, chọn model/CPU-GPU, health check, mở browser, backup/restore |
| Evennia | Session, commands, typeclasses, rooms/exits/objects/NPC, persistence |
| SQLite | Nhân vật, thế giới, tiến trình, quest, lịch sử |
| AI Gateway | Lấy context, tạo prompt, gọi llama.cpp, parse/validate |
| llama.cpp | Chạy GGUF local |
| Canonical/Data | Dữ liệu thế giới có nguồn gốc chương/đoạn |

## 5. Ranh giới AI vs Game Engine

| Chức năng | AI | Python/Evennia |
|---|---|---|
| Mô tả cảnh | Sinh | Cung cấp dữ kiện |
| Hội thoại NPC | Sinh | Cung cấp tính cách/trạng thái |
| Đề xuất quest | Đề xuất | Kiểm tra/tạo hợp lệ |
| Sát thương, tu vi, thăng cấp | Không | Có |
| Vật phẩm, tiền, hoàn thành quest | Không tự quyết | Có |

AI không truy cập DB, không gọi hàm đổi state.

## 6. Luồng AI

1. Nhận lệnh. 2. Phân tích ý định. 3. Truy xuất context. 4. Gửi model. 5. Nhận JSON. 6. Validate. 7. Engine kiểm luật. 8. Transaction. 9. Log. 10. Sinh lời kể. 11. Trả client.

Gọi nền (Twisted/thread an toàn), timeout, fallback template khi lỗi.

## 7. Ánh xạ dữ liệu → Evennia

| `data/game` | Evennia |
|---|---|
| `world.json` | Room + Exit (direction, to) |
| `npcs.json` | NPC (faction, location, personality, traits, stats, dialogue) |
| `items.json` | Item (type, rarity, stats, price) |
| `quests.json` | Quest (stages, objective, conditions, rewards) |
| `progression.json` | Realm + exp curve |
| `combat.json` | Combat settings |
| `ranks.json` | Office static data |
| `player.json` | Character creation |

Importer idempotent, giữ provenance.

## 8. Bảo mật

- Chỉ bind `127.0.0.1`; không mở LAN/WAN.
- Kiểm tra Origin/Host; token cho endpoint điều khiển nếu cần.
- Không đưa filesystem/admin endpoint vào frontend.
- Không log secret.

## 9. Layout dữ liệu

```
%LOCALAPPDATA%\ThienHaKieuHung\
├── Runtime\
├── AI\llama.cpp, models\
├── Data\canonical, world\
├── Saves\database.sqlite3, backups\
├── Config\
└── Logs\
```

Thư mục cài đặt chứa tài nguyên bất biến; LocalAppData chứa save/config/model/log.

## 10. Test & CI

- pytest + `evennia test`; test trong `tests/`.
- GitHub Actions: cài requirements, `python -c "import evennia"`, `pytest`.

## 11. Version

- Evennia 6.1.0, Django 6.0.x, Twisted 24.11, Python 3.12.
- Model Qwen2.5-1.5B Q4_K_M; llama.cpp local.