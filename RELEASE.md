# Release — Thiên Hạ Kiêu Hùng

## Portable build (recommended)

A self-contained, relocatable package: bundled CPython (embeddable) + Evennia +
PySide6 + the game dir. No Python/Evennia install needed on the target PC.

```powershell
# 1. cài deps build (chỉ 1 lần)
.\.venv\Scripts\pip install pyinstaller   # optional, cho launcher GUI onedir
# 2. build portable (tải embeddable Python + cài evennia/PySide6)
.\packaging\build-portable.ps1
```

Artifacts:
- `release\ThienHaKieuHung-<version>-portable.zip` (~1.8 GB, gồm PySide6 + llama runtime)
- `release\manifest.json` (version + url + sha256)

Layout trong zip:
```
ThienHaKieuHung-portable\
  python\        # CPython 3.12 embeddable + site-packages (evennia, PySide6, httpx)
  thienha\       # game dir (server/conf, typeclasses, data, world, web)
  launcher\      # launcher package (PySide6 GUI)
  runtime\llama\ # llama.cpp (optional; AI tắt mặc định)
  run.bat        # chạy launcher GUI
  start-server.bat  # chạy Evennia + mở browser
  version.json
```

Chạy: copy nguyên thư mục sang máy/USB → `run.bat` (launcher) hoặc `start-server.bat`.
Không cần admin, không ghi registry. AI tắt mặc định (`AI_ENABLED=False`).

## Build onedir + installer (optional)

```powershell
.\.venv\Scripts\pip install pyinstaller
.\packaging\build.ps1      # PyInstaller onedir; iscc optional
.\packaging\manifest.ps1   # portable zip + manifest (dist\ThienHaKieuHung)
```

Artifacts:
- `installer\Output\ThienHaKieuHung-Setup.exe` (nếu có iscc)
- `release\ThienHaKieuHung-<version>-portable.zip`
- `release\manifest.json`

## Cài đặt

- Chạy `ThienHaKieuHung-Setup.exe`, chọn thư mục (mặc định `%LOCALAPPDATA%\ThienHaKieuHung\Game`).
- Không cần admin, không ghi registry/system file.
- Cài lần đầu xong, copy nguyên thư mục sang máy/USB → chạy portable.

## Model & llama.cpp

Xem `docs/MODEL_SETUP.md`.

## Update / rollback

- Launcher `Check Update` đọc `manifest.json` (GitHub Releases URL hoặc file://).
- Tải zip → verify SHA256 → backup → stage → migrate → swap → restart.
- Lỗi → rollback từ `.old` + backup.

## Test trước release

- `pytest`, `evennia test`.
- Cài offline (không model), Start/Stop/Open/Backup.
- Copy thư mục portable.
- Upgrade giữ saves; update sai SHA256 → rollback.