import json
import tempfile
from pathlib import Path

from launcher import config, hardware, health, update


def test_config_defaults():
    cfg = config.load()
    assert "game_url" in cfg
    assert cfg["context"] > 0


def test_hardware():
    assert hardware.cpu_threads() >= 1
    assert "gpu" in hardware.gpu()


def test_health_closed_port():
    assert health.check(59999, timeout=0.5) is False


def test_update_manifest_and_sha256():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        payload = {"version": "1.2.3", "url": "file://" + str(d / "u.zip"), "sha256": "abc"}
        mpath = d / "manifest.json"
        mpath.write_text(json.dumps(payload), encoding="utf-8")
        m = update.read_manifest("file://" + str(mpath))
        assert m["version"] == "1.2.3"

        f = d / "a.bin"
        f.write_bytes(b"hello")
        digest = update.sha256(f)
        assert update.verify(f, digest)
        assert not update.verify(f, "bad")