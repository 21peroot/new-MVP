from pathlib import Path
from engine import cli


def test_ai_visual_cache_path_changes_when_prompt_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    (tmp_path / "public").mkdir()
    project = cli.load_project(Path(__file__).parents[1] / "examples" / "sample-project.json")
    scene = project.scenes[0]
    scene.visual.mode = "ai"
    scene.visual.media_path = None
    scene.visual.prompt = "A blue planet in deep space"
    generated = []

    class FakeRouter:
        def generate(self, prompt, output_path):
            generated.append((prompt, output_path))
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(b"image" * 300)
            return output_path

    monkeypatch.setattr("engine.providers.FreeFirstImageRouter", FakeRouter)
    cli._prepare_visuals(project, project.project_id, tmp_path / "storage")
    first_path = scene.visual.media_path
    scene.visual.media_path = None
    scene.visual.prompt = "A red planet surrounded by rings"
    scene.visual.layers = []
    cli._prepare_visuals(project, project.project_id, tmp_path / "storage")
    second_path = scene.visual.media_path
    assert first_path != second_path
    assert len(generated) == 4
    assert len(scene.visual.layers) == 2
    assert (tmp_path / "public" / first_path).is_file()
    assert (tmp_path / "public" / second_path).is_file()