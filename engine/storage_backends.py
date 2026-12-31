from __future__ import annotations
from pathlib import Path
from typing import Protocol
import shutil

class StorageBackend(Protocol):
    def put(self, source: Path, key: str) -> str: ...
    def get(self, key: str, destination: Path) -> Path: ...
    def delete(self, key: str) -> None: ...

class LocalStorageBackend:
    """Persistent local filesystem adapter; replace with an S3-compatible adapter for cloud storage."""
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)
    def _target(self, key: str) -> Path:
        target = (self.root / key).resolve()
        if self.root not in target.parents and target != self.root:
            raise ValueError("Storage key escapes configured root")
        return target
    def put(self, source: Path, key: str) -> str:
        if not source.is_file():
            raise FileNotFoundError(source)
        target = self._target(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        return "file://" + str(target)
    def get(self, key: str, destination: Path) -> Path:
        source = self._target(key)
        if not source.is_file():
            raise FileNotFoundError(source)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        return destination
    def delete(self, key: str) -> None:
        target = self._target(key)
        if target.is_file():
            target.unlink()
