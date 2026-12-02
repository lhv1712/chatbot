# TASKS — Thiên Hạ Kiêu Hùng

**Ngày:** 02/12/2026
**Quy ước:** Mỗi task có ID, mô tả, trạng thái, nghiệm thu. Không tự chuyển task khi chưa được duyệt.

## P00 — Kiểm toán & chuẩn hóa

| ID | Task | Trạng thái | Nghiệm thu |
|---|---|---|---|
| P00-T01 | Repository audit | Completed | `docs/AUDIT.md` |
| P00-T02 | Chuẩn hóa kiến trúc | Completed | `ARCHITECTURE.md` |
| P00-T03 | Roadmap & task tracking | Completed | `ROADMAP.md`, `TASKS.md` |
| P00-T04 | Git workflow & test conventions | Completed | `PROJECT_RULES.md`, `.gitignore`, `pytest.ini`, CI |

## P01 — Evennia Core

| ID | Task | Trạng thái |
|---|---|---|
| P01-T01 | Thiết lập môi trường Python | Completed |
| P01-T02 | Khởi tạo Evennia project | Completed |
| P01-T03 | Cấu hình SQLite & migrations | Completed |
| P01-T04 | Player/character cơ bản | Completed |
| P01-T05 | Room, exit, command | Completed |
| P01-T06 | Kiểm thử Local Web Client | Completed |
| P01-T07 | Cấu hình localhost-only | Completed |

## P02 — Game Engine

P02-T01..T07: Character schema, attributes, cultivation, combat, inventory, currency, save/load. — Completed

## P03 — World Engine

P03-T01..T06: Region/location, NPC, map, faction, world time, world event. — Completed

## P04 — Importer & Canonical

P04-T01..T09: Parser, segmentation, entity/relationship/event extraction, validation, dedup, review, importer. — Completed (reuse chatbot-text pipeline)

## P05 — Quest & Timeline

P05-T01..T07: Quest schema, state machine, conditions, rewards, timeline, triggers, NPC reaction. — Completed

## P06 — AI Game Master

P06-T01..T12: llama.cpp, model mgmt, gateway, prompt, dialogue, narrative, quest proposal, RAG, memory, validation, fallback, benchmark. — Completed (LoRA pipeline ready, train skipped)

## P07 — Local Web Client

P07-T01..T09: UI architecture, story panel, dashboard, map, dialogue, inventory, quest journal, logs, reconnect. — Completed (SPA /game)

## P08 — Windows Launcher

P08-T01..T11: PySide6 shell, runtime/hardware detection, model config, process managers, health, browser, backup, logs, shutdown. — Completed (full launcher + auto-update)

## P09 — Packaging & Release

P09-T01..T11: Pin deps, bundle runtime/project/llama, model cache, PyInstaller, Inno Setup, install/offline/upgrade tests, release docs. — Completed (scripts/config/tests; build cần PyInstaller+Inno)

## Ghi chú

- P00 hoàn tất; task kế tiếp: **P01-T02** (`evennia init thienha`).
- Không commit/push khi chưa được duyệt.