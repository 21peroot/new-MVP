from __future__ import annotations
import sqlite3
from pathlib import Path
from .storage import sha256_file

class AssetCatalog:
    def __init__(self, db_path: Path):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(db_path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS assets (
          asset_id TEXT PRIMARY KEY, path TEXT NOT NULL, kind TEXT NOT NULL,
          source_url TEXT, creator TEXT, license TEXT NOT NULL,
          usage_notes TEXT, checksum_sha256 TEXT, review_status TEXT NOT NULL)""")
        self.db.commit()
    def register(self, asset_id: str, path: Path, kind: str, license_name: str,
                 source_url=None, creator=None, usage_notes=""):
        if not path.is_file():
            raise FileNotFoundError(path)
        if not license_name.strip():
            raise ValueError("A license identifier or UNVERIFIED is required")
        self.db.execute("INSERT OR REPLACE INTO assets VALUES(?,?,?,?,?,?,?,?,?)",
          (asset_id, str(path.resolve()), kind, source_url, creator, license_name,
           usage_notes, sha256_file(path), "NEEDS_REVIEW"))
        self.db.commit()
    def approve(self, asset_id: str, reviewer_note: str = "") -> None:
        row = self.db.execute("SELECT license FROM assets WHERE asset_id=?", (asset_id,)).fetchone()
        if row is None:
            raise KeyError(f"Unknown asset: {asset_id}")
        if row["license"] == "UNVERIFIED":
            raise PermissionError("Cannot approve an asset while its license is UNVERIFIED")
        self.db.execute("UPDATE assets SET review_status='APPROVED', usage_notes=? WHERE asset_id=?",
                        (reviewer_note or "License reviewed by operator", asset_id))
        self.db.commit()
    def get_approved(self, asset_id: str) -> dict:
        row = self.db.execute("SELECT * FROM assets WHERE asset_id=?", (asset_id,)).fetchone()
        if row is None:
            raise KeyError(f"Unknown asset: {asset_id}")
        item = dict(row)
        if item["license"] == "UNVERIFIED" or item["review_status"] != "APPROVED":
            raise PermissionError(f"Asset {asset_id} is not approved for publication")
        path = Path(item["path"])
        if not path.is_file():
            raise FileNotFoundError(item["path"])
        if sha256_file(path) != item["checksum_sha256"]:
            raise RuntimeError(f"Asset {asset_id} changed after registration; register and review again")
        return item
    def close(self):
        self.db.close()
