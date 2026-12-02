# P09 — Packaging & Release: Kết quả

**Ngày:** 02/12/2026

## 1. Đã tạo

- `version.json` (0.1.0), `launcher.spec` (PyInstaller onedir), `packaging/build.ps1`, `packaging/manifest.ps1`, `installer/thienha.iss`, `RELEASE.md`, `docs/MODEL_SETUP.md`.
- Launcher paths chuyển sang install dir/portable: `<Cài đặt>\{models, runtime\llama, Saves, Config}`.
- `launcher/setup.py`: detect GPU, link tải llama.cpp/model, `validate_gguf`, `validate_llama_dir`; nút **Setup** trong UI.
- `.gitignore`: bỏ qua `runtime/`, `models/`, `Saves/`, `Config/`.

## 2. Tính chất cài đặt

- Inno `PrivilegesRequired=lowest`, `Uninstallable=no`, `CreateUninstall=no`, không registry/association.
- Thư mục tùy chọn, mặc định `%LOCALAPPDATA%\ThienHaKieuHung\Game`.
- Portable: copy nguyên thư mục (save/config đi kèm).

## 3. Test

- `pytest` → **9 passed** (P08 + P09 setup).
- `evennia test` → **26 tests OK**.
- Chưa chạy PyInstaller/Inno (chưa cài pyinstaller/iscc).

## 4. Hướng dẫn người dùng

- Model/llama.cpp: `docs/MODEL_SETUP.md`.
- Build/release: `RELEASE.md`.

## 5. Kết luận

P09 PASS ở mức script/config/test. Cần chạy `packaging\build.ps1` trên máy có PyInstaller + Inno Setup để tạo installer; model do người dùng đặt.