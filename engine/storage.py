from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

def ensure_project_dirs(root: Path, project_id: str) -> Path:
    base = root / "projects" / project_id
    for name in ("research", "scripts", "storyboards", "assets", "audio", "renders", "subtitles", "reports"):
        (base / name).mkdir(parents=True, exist_ok=True)
    return base

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()
