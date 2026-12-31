from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from .state import StateStore

@dataclass(frozen=True)
class StageTask:
    name: str
    input_checksum: str
    action: Callable[[], str]
    dependencies: tuple[str, ...] = ()

class PipelineRunner:
    """Small deterministic stage runner with dependency checks and checksum-based reuse."""
    def __init__(self, state: StateStore, job_id: str):
        self.state = state
        self.job_id = job_id

    def run(self, tasks: list[StageTask]) -> dict[str, str]:
        completed: dict[str, str] = {}
        for task in tasks:
            missing = [dep for dep in task.dependencies if dep not in completed]
            if missing:
                raise RuntimeError(f"Stage {task.name} dependencies are not complete: {missing}")
            previous = self.state.get_stage(self.job_id, task.name)
            if previous and previous["status"] == "COMPLETED" and previous["input_checksum"] == task.input_checksum:
                output = previous.get("output_uri")
                if output and (not output.startswith("file://") or Path(output[7:]).exists()):
                    completed[task.name] = output
                    continue
            self.state.set_stage(self.job_id, task.name, "RUNNING", task.input_checksum)
            try:
                output = task.action()
                self.state.set_stage(self.job_id, task.name, "COMPLETED", task.input_checksum, output)
                completed[task.name] = output
            except Exception as exc:
                self.state.set_stage(self.job_id, task.name, "FAILED", task.input_checksum, error=str(exc))
                raise
        return completed
