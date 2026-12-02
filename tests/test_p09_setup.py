import tempfile
from pathlib import Path

from launcher import setup


def test_validate_gguf_small():
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "a.gguf"
        f.write_bytes(b"GGUF")
        ok, msg = setup.validate_gguf(f)
        assert not ok


def test_validate_gguf_valid_sparse():
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "big.gguf"
        with open(f, "wb") as fh:
            fh.write(b"GGUF")
            fh.truncate(101 * 1024 * 1024)
        ok, msg = setup.validate_gguf(f)
        assert ok, msg


def test_validate_llama_dir_missing():
    with tempfile.TemporaryDirectory() as d:
        ok, msg = setup.validate_llama_dir(d)
        assert not ok


def test_recommended_build():
    assert "CUDA" in setup.recommended_build({"gpu": True, "name": "RTX"})
    assert "Vulkan" in setup.recommended_build({"gpu": False, "name": None})