"""Process manager for Evennia + llama.cpp."""
import subprocess
from pathlib import Path

from . import paths


def start_llama(cfg):
    llama_dir = cfg.get("llama_dir") or ""
    candidates = []
    if llama_dir:
        candidates.append(Path(llama_dir) / "llama-server.exe")
    candidates.append(paths.LLAMA)
    candidates.append(paths.LLAMA_DIR / "llama-server.exe")
    llama = None
    for c in candidates:
        if c.exists():
            llama = c
            break
    if not llama:
        raise FileNotFoundError("llama-server.exe (chưa chọn thư mục runtime/llama)")
    model = cfg.get("model") or cfg.get("model_path") or ""
    if not model or not Path(model).exists():
        raise FileNotFoundError(model)
    args = [
        str(llama),
        "-m",
        model,
        "--host",
        "127.0.0.1",
        "--port",
        "8080",
        "-c",
        str(cfg.get("context", 16384)),
        "-np",
        "4",
        "-ngl",
        str(cfg.get("ngl", 0)),
    ]
    if cfg.get("threads"):
        args += ["--threads", str(cfg["threads"])]
    lora = cfg.get("lora")
    if lora and Path(lora).exists():
        args += ["--lora", lora]
    flags = 0
    if hasattr(subprocess, "CREATE_NO_WINDOW"):
        flags |= subprocess.CREATE_NO_WINDOW
    try:
        return subprocess.Popen(
            args, cwd=str(paths.MODELS), creationflags=flags, start_new_session=True
        )
    except OSError:
        # Some hosts (service/twistd) reject the extra flags.
        return subprocess.Popen(args, cwd=str(paths.MODELS))


def stop_llama(proc):
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except Exception:
            proc.kill()


def start_evennia():
    return subprocess.run(paths.evennia_cmd() + ["start"], cwd=str(paths.GAME), check=False)


def stop_evennia():
    return subprocess.run(paths.evennia_cmd() + ["stop"], cwd=str(paths.GAME), check=False)


def open_game(url):
    import webbrowser

    webbrowser.open(url)