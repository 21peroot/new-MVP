from pathlib import Path
from engine.pipeline import PipelineRunner, StageTask
from engine.state import StateStore

def test_pipeline_reuses_completed_stage_with_same_checksum(tmp_path: Path):
    state = StateStore(tmp_path / "state.sqlite3")
    calls = []
    runner = PipelineRunner(state, "job1")
    tasks = [StageTask("prepare", "abc", lambda: calls.append("ran") or "storage://out")]
    first = runner.run(tasks)
    second = runner.run(tasks)
    assert first == second
    assert calls == ["ran"]
    state.close()

def test_pipeline_checks_dependencies(tmp_path: Path):
    state = StateStore(tmp_path / "state.sqlite3")
    runner = PipelineRunner(state, "job2")
    task = StageTask("render", "x", lambda: "storage://out", dependencies=("storyboard",))
    try:
        runner.run([task])
        assert False, "dependency should have failed"
    except RuntimeError:
        pass
    state.close()
