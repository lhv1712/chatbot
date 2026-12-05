"""PySide6 launcher window."""
import sys

from PySide6 import QtWidgets

from . import backup, config, hardware, health, paths, process, setup


class Launcher(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.cfg = config.load()
        self.llama = None
        self.setWindowTitle("Thiên Hạ Kiêu Hùng — Launcher")
        self.resize(720, 520)

        root = QtWidgets.QVBoxLayout(self)
        self.status = QtWidgets.QLabel("Sẵn sàng")
        root.addWidget(self.status)

        row = QtWidgets.QHBoxLayout()
        self.model = QtWidgets.QComboBox()
        self.model.addItems([p.name for p in paths.MODELS.glob("*.gguf")] if paths.MODELS.exists() else [])
        row.addWidget(QtWidgets.QLabel("Model"))
        row.addWidget(self.model, 1)
        root.addLayout(row)

        btns = QtWidgets.QHBoxLayout()
        for name, slot in [
            ("Start", self.start),
            ("Chọn llama", self.choose_llama),
            ("Stop", self.stop),
            ("Open Game", self.open_game),
            ("Backup", self.do_backup),
            ("Setup", self.open_setup),
            ("Tải Model", self.download_model),
            ("Check Update", self.check_update),
        ]:
            b = QtWidgets.QPushButton(name)
            b.clicked.connect(slot)
            btns.addWidget(b)
        root.addLayout(btns)

        self.log = QtWidgets.QPlainTextEdit()
        self.log.setReadOnly(True)
        root.addWidget(self.log, 1)

    def log_line(self, text):
        self.log.appendPlainText(text)

    def choose_llama(self):
        from pathlib import Path

        llama_dir = QtWidgets.QFileDialog.getExistingDirectory(
            self, "Chọn thư mục chứa llama-server.exe", str(paths.LLAMA_DIR)
        )
        if not llama_dir:
            return
        exe = Path(llama_dir) / "llama-server.exe"
        if not exe.exists():
            self.log_line(f"llama: không thấy llama-server.exe trong {llama_dir}")
            self.status.setText("Chọn llama thất bại")
            return
        self.cfg["llama_dir"] = llama_dir
        config.save(self.cfg)
        self.log_line(f"llama thư mục: {llama_dir}")
        self.status.setText("Đã chọn thư mục llama")

    def start(self):
        self.cfg["model"] = str(paths.MODELS / self.model.currentText()) if self.model.currentText() else ""
        info = hardware.gpu()
        self.cfg["ngl"] = hardware.ngl(info)
        self.cfg["threads"] = self.cfg.get("threads") or hardware.cpu_threads()
        config.save(self.cfg)
        try:
            self.llama = process.start_llama(self.cfg)
            self.log_line("llama started")
        except Exception as e:
            self.log_line(f"llama error: {e}")
        process.start_evennia()
        self.log_line("evennia start")
        self.status.setText("Đang khởi động…")

    def stop(self):
        process.stop_evennia()
        process.stop_llama(self.llama)
        self.log_line("stopped")
        self.status.setText("Đã dừng")

    def open_game(self):
        process.open_game(self.cfg.get("game_url", "http://127.0.0.1:4001/game/"))

    def do_backup(self):
        path = backup.backup()
        self.log_line(f"backup: {path}")

    def open_setup(self):
        setup.ensure_dirs()
        info = setup.gpu()
        self.log_line(f"GPU: {info.get('name') or 'không'} · build: {setup.recommended_build(info)}")
        self.log_line(f"Tải llama.cpp: {setup.LLAMA_RELEASES}")
        self.log_line(f"Model 1.5B: {setup.MODEL_1_5B}")

        llama_dir = QtWidgets.QFileDialog.getExistingDirectory(self, "Chọn thư mục runtime/llama", str(paths.LLAMA_DIR))
        if llama_dir:
            ok, msg = setup.validate_llama_dir(llama_dir)
            self.log_line(f"llama: {msg}")
            if ok:
                self.cfg["llama_dir"] = llama_dir
                config.save(self.cfg)

        model, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Chọn file GGUF", str(paths.MODELS), "GGUF (*.gguf)")
        if model:
            ok, msg = setup.validate_gguf(model)
            self.log_line(f"model: {msg}")
            if ok:
                self.cfg["model"] = model
                config.save(self.cfg)
        self.status.setText("Setup xong")

    def check_update(self):
        url = self.cfg.get("update_url")
        if not url:
            self.log_line("chưa cấu hình update_url")
            return
        try:
            m = update_manifest(url)
            self.log_line(f"manifest: {m}")
        except Exception as e:
            self.log_line(f"update error: {e}")

    def download_model(self):
        import threading

        self.log_line("Đang tải model Qwen2.5-1.5B…")

        def work():
            try:
                p = setup.download_model(
                    progress=lambda d, t: self.log_line(
                        f"  {d // (1 << 20)} MB / {t // (1 << 20)} MB"
                    )
                )
                self.log_line(f"model: {p}")
                self.status.setText("Đã tải model")
            except Exception as e:
                self.log_line(f"download error: {e}")

        threading.Thread(target=work, daemon=True).start()


def update_manifest(url):
    from . import update

    return update.read_manifest(url)


def main():
    app = QtWidgets.QApplication(sys.argv)
    w = Launcher()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()