"""Hardware detection (CPU/RAM/GPU)."""
import os
import shutil
import subprocess


def cpu_threads():
    return os.cpu_count() or 4


def ram_gb():
    try:
        import psutil

        return round(psutil.virtual_memory().total / 1e9, 1)
    except Exception:
        return None


def gpu():
    exe = shutil.which("nvidia-smi")
    if not exe:
        return {"gpu": False, "name": None}
    try:
        out = subprocess.check_output([exe, "--query-gpu=name", "--format=csv,noheader"], text=True)
        name = out.strip().splitlines()[0]
        return {"gpu": True, "name": name}
    except Exception:
        return {"gpu": False, "name": None}


def ngl(gpu_info):
    return 99 if gpu_info.get("gpu") else 0