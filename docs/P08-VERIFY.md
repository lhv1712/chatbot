# P08 — Windows Launcher: Kết quả

**Ngày:** 02/12/2026

## 1. Module

- `launcher/`: app (PySide6), paths, config, hardware, process, health, backup, update, run.ps1.
- Config: `%LOCALAPPDATA%\ThienHaKieuHung\Config\launcher.json`.
- Saves/backup: `%LOCALAPPDATA%\ThienHaKieuHung\Saves`.

## 2. Chức năng

- Start/Stop Evennia + llama.cpp; health 4000/4001/8080; mở `/game`.
- Hardware detect CPU/RAM/GPU (nvidia-smi optional); chọn model GGUF/LoRA, threads/context/ngl.
- Backup/restore SQLite.
- Auto-update: manifest URL/file:// → tải zip → SHA256 → stage → migrate → swap → restart → rollback.
- Log pane.

## 3. Test

- `pytest` → **5 passed** (config, hardware, health, update manifest/sha256).
- `evennia test` → **26 tests OK**.
- GUI chạy tay: `launcher\run.ps1` (hoặc `python -m launcher.app`).

## 4. Kết luận

P08 PASS: full launcher logic + PySide6 UI, auto-update an toàn (stage/backup/rollback). Chưa đóng gói installer (P09).