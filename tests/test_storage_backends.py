from pathlib import Path
import pytest
from engine.storage_backends import LocalStorageBackend

def test_local_storage_round_trip(tmp_path: Path):
    source = tmp_path / "source.txt"
    source.write_text("video asset", encoding="utf-8")
    backend = LocalStorageBackend(tmp_path / "bucket")
    uri = backend.put(source, "projects/demo/assets/source.txt")
    assert uri.startswith("file://")
    target = tmp_path / "download" / "copy.txt"
    backend.get("projects/demo/assets/source.txt", target)
    assert target.read_text(encoding="utf-8") == "video asset"

def test_storage_rejects_path_traversal(tmp_path: Path):
    source = tmp_path / "source.txt"
    source.write_text("test", encoding="utf-8")
    backend = LocalStorageBackend(tmp_path / "bucket")
    with pytest.raises(ValueError):
        backend.put(source, "../escape.txt")
