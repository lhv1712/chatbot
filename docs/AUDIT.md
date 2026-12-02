# P00-T01 — Repository Audit

**Ngày:** 02/12/2026
**Phạm vi:** Chỉ đọc. Không sửa code, không cài package, không khởi tạo Evennia project, không tạo DB, không commit.

## 1. Cấu trúc `D:\code`

| Thành phần | Loại | Vai trò | Trạng thái |
|---|---|---|---|
| `streamlit_app.py`, `requirements.txt`, `README.md` | Streamlit app | Chatbot mẫu (OpenAI GPT-3.5) | Giữ nguyên, không thay thế |
| `chatbot-text/` | Dữ liệu + pipeline | Tiểu thuyết, canonical, game data, tools | Nguồn dữ liệu cho game |
| `chatbot-text/models/` | Runtime AI | `llama-server.exe`, model Qwen2.5-1.5B Q4_K_M | Đã có |
| `thien-ha-kieu-hung-game/` | Repo game mới | Evennia project (P00) | Mới tạo `.venv` |
| `text-game.7z` | Archive | Bản Streamlit cũ (nén) | Chỉ tham chiếu |
| `.github/`, `.devcontainer/` | CI/devcontainer | Cấu hình Streamlit template | Không dùng cho game |

> Ghi chú: `text-game/` và `text-v2/` (FastAPI + React) từng tồn tại trong phiên làm việc trước nhưng hiện **không còn** trong `D:\code`; chỉ còn `text-game.7z`. Không dùng làm engine.

## 2. Ngôn ngữ, Python, dependency, entrypoint

- **Root:** Python + Streamlit; entrypoint `streamlit_app.py`; deps `streamlit`, `openai`.
- **chatbot-text:** Python 3.12 (stdlib pipeline); không có entrypoint web; tools trong `tools/`.
- **Repo game mới:** Python 3.12 venv; đã cài Evennia 6.1.0, PySide6 6.12.1, httpx 0.29.0.

## 3. Module importer / Markdown hiện có

- `chatbot-text/tools/split_chapters.py`, `summarize.py`, `extract.py`, `aggregate.py`, `enrich.py`, `supplement.py`, `build_game_data.py`, `validate*.py`, `audit_all_data.py`.
- Đầu ra: `chatbot-text/data/canonical/*`, `chatbot-text/data/game/*`.
- Không có importer vào Evennia (P04-T09 chưa làm).

## 4. Tài liệu kiến trúc hiện có

- `Ke_hoach_Thien_Ha_Kieu_Hung_Local_Game.md` (kế hoạch gốc, 826 dòng).
- `chatbot-text/data/README.md` (mô tả dữ liệu).
- Không có `ARCHITECTURE.md`/`ROADMAP.md`/`TASKS.md`/`PROJECT_RULES.md` ở repo game mới → P00-T02..T04 tạo.

## 5. Dữ liệu sẵn sàng

`chatbot-text/data/game/index.json`: 327 locations, 365 NPC, 20 items, 405 quests, 13 realms, 115 offices; start `duong-phu`; audit PASS.

## 6. Khả năng tạo Evennia project

- Evennia 6.1.0 cài trong `.venv`, tương thích Python 3.12 (Django 6).
- Chưa `evennia init`; chưa migrate; chưa cấu hình localhost.

## 7. Rủi ro & dependency

| Rủi ro | Mức | Giảm thiểu |
|---|---|---|
| Lẫn kiến trúc Streamlit/FastAPI | Cao | Tách repo game mới, ghi rõ trong ARCHITECTURE |
| Evennia learning curve | Trung | P01 proof-of-concept |
| Schema data/game lệch Evennia | Trung | Importer mapping + validate (P04) |
| Cổng 8080 bị chiếm | Thấp | Kiểm tra/reuse llama-server |
| Model lớn trong repo | Thấp | `.gitignore` models/ |

## 8. Đề xuất task tiếp theo

1. **P00-T02**: viết `ARCHITECTURE.md` (Evennia 6.1.0, SQLite, llama.cpp, PySide6).
2. **P00-T03**: `ROADMAP.md` + `TASKS.md`.
3. **P00-T04**: `PROJECT_RULES.md`, `.gitignore`, `pytest.ini`, CI.
4. Sau P00: **P01-T01** tạo venv (đã có) → **P01-T02** `evennia init thienha`.

## 9. Kết luận

Repo game mới đủ điều kiện bắt đầu P01. Chưa có blocker; việc chính là chuẩn hóa tài liệu và quy ước (P00-T02..T04).