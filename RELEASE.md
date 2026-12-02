# Release — Thiên Hạ Kiêu Hùng

## Build

```powershell
# 1. cài deps build
.\.venv\Scripts\pip install pyinstaller
# 2. build onedir + installer
.\packaging\build.ps1
# 3. tạo portable zip + manifest
.\packaging\manifest.ps1
```

Artifacts:
- `installer\Output\ThienHaKieuHung-Setup.exe` (portable, no registry)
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