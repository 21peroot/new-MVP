from __future__ import annotations
import sqlite3
from pathlib import Path
from .storage import utc_now

class StateStore:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS stages (
          job_id TEXT NOT NULL, stage TEXT NOT NULL, status TEXT NOT NULL,
          input_checksum TEXT, output_uri TEXT, error TEXT,
          started_at TEXT, completed_at TEXT, PRIMARY KEY(job_id, stage))""")
        self.db.commit()
    def set_stage(self, job_id: str, stage: str, status: str, input_checksum=None,
                  output_uri=None, error=None):
        now = utc_now()
        self.db.execute("""INSERT INTO stages VALUES(?,?,?,?,?,?,?,?)
          ON CONFLICT(job_id,stage) DO UPDATE SET status=excluded.status,
          input_checksum=excluded.input_checksum, output_uri=excluded.output_uri,
          error=excluded.error,
          started_at=CASE WHEN excluded.status='RUNNING' THEN excluded.started_at ELSE stages.started_at END,
          completed_at=CASE WHEN excluded.status IN ('COMPLETED','FAILED') THEN excluded.completed_at ELSE stages.completed_at END""",
          (job_id, stage, status, input_checksum, output_uri, error,
           now if status == "RUNNING" else None,
           now if status in ("COMPLETED", "FAILED") else None))
        self.db.commit()
    def get_stage(self, job_id: str, stage: str):
        row = self.db.execute("SELECT * FROM stages WHERE job_id=? AND stage=?", (job_id, stage)).fetchone()
        return dict(row) if row else None
    def close(self):
        self.db.close()
