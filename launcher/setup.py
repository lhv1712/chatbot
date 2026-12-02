"""Model / llama.cpp setup helpers."""
import subprocess
from pathlib import Path

from . import hardware, paths

MODEL_1_5B = (
    "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/"
    "qwen2.5-1.5b-instruct-q4_k_m.gguf"
)
MODEL_3B = (
    "https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/"
    "qwen2.5-3b-instruct-q4_k_m.gguf"
)
LLAMA_RELEASES = "https://github.com/ggml-org/llama.cpp/releases"


def gpu():
    return hardware.gpu()


def recommended_build(gpu_info=None):
    info = gpu_info or gpu()
    if info.get("gpu"):
        return "CUDA 12 (cuda-x64)"
    return "Vulkan (vulkan-x64)"


def validate_gguf(path):
    p = Path(path)
    if not p.exists() or p.stat().st_size < 100 * 1024 * 1024:
        return False, "File GGUF không tồn tại hoặc < 100 MB."
    with open(p, "rb") as f:
        magic = f.read(4)
    if magic != b"GGUF":
        return False, "Không phải file GGUF (magic sai)."
    return True, "GGUF hợp lệ."


def validate_llama_dir(path):
    d = Path(path)
    exe = d / "llama-server.exe"
    if not exe.exists():
        return False, "Không thấy llama-server.exe trong thư mục."
    try:
        r = subprocess.run([str(exe), "--version"], capture_output=True, text=True, timeout=20)
        if r.returncode != 0:
            return False, f"llama-server --version lỗi ({r.returncode})."
    except Exception as e:
        return False, f"Không chạy được llama-server: {e}"
    return True, "llama.cpp hợp lệ."


def ensure_dirs():
    paths.MODELS.mkdir(parents=True, exist_ok=True)
    paths.LLAMA_DIR.mkdir(parents=True, exist_ok=True)
    paths.SAVES.mkdir(parents=True, exist_ok=True)
    paths.CONFIG.parent.mkdir(parents=True, exist_ok=True)