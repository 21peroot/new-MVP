from __future__ import annotations
import os
import shutil
from pathlib import Path
from typing import Protocol

class StorageBackend(Protocol):
    def put(self, source: Path, key: str) -> str: ...
    def get(self, key: str, destination: Path) -> Path: ...
    def delete(self, key: str) -> None: ...

def _safe_key(key: str) -> str:
    normalized = key.replace("\\", "/").strip("/")
    if not normalized or any(part in ("", ".", "..") for part in normalized.split("/")):
        raise ValueError("Storage key must be a non-empty relative path without traversal segments")
    return normalized

class LocalStorageBackend:
    """Persistent local filesystem adapter; suitable for development and a mounted volume."""
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)
    def _target(self, key: str) -> Path:
        target = (self.root / _safe_key(key)).resolve()
        if self.root not in target.parents:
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

class S3CompatibleStorageBackend:
    """S3-compatible object storage adapter (e.g. R2 or another S3 API provider)."""
    def __init__(self, bucket: str | None = None, endpoint_url: str | None = None,
                 access_key: str | None = None, secret_key: str | None = None,
                 region: str | None = None):
        try:
            import boto3
        except ImportError as exc:
            raise RuntimeError("Install cloud storage support: pip install '.[cloud]'") from exc
        self.bucket = bucket or os.getenv("S3_BUCKET", "")
        if not self.bucket:
            raise RuntimeError("S3_BUCKET is not configured")
        self.client = boto3.client(
            "s3",
            endpoint_url=endpoint_url or os.getenv("S3_ENDPOINT_URL") or None,
            aws_access_key_id=access_key or os.getenv("S3_ACCESS_KEY_ID"),
            aws_secret_access_key=secret_key or os.getenv("S3_SECRET_ACCESS_KEY"),
            region_name=region or os.getenv("S3_REGION", "auto"),
        )
    def put(self, source: Path, key: str) -> str:
        if not source.is_file():
            raise FileNotFoundError(source)
        safe = _safe_key(key)
        self.client.upload_file(str(source), self.bucket, safe)
        return f"s3://{self.bucket}/{safe}"
    def get(self, key: str, destination: Path) -> Path:
        safe = _safe_key(key)
        destination.parent.mkdir(parents=True, exist_ok=True)
        self.client.download_file(self.bucket, safe, str(destination))
        return destination
    def delete(self, key: str) -> None:
        self.client.delete_object(Bucket=self.bucket, Key=_safe_key(key))
