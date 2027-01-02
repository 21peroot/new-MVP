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
    first_layers = {layer.role: layer.media_path for layer in scene.visual.layers}
    scene.visual.media_path = None
    scene.visual.prompt = "A red planet surrounded by rings"
    scene.visual.layers = []
    cli._prepare_visuals(project, project.project_id, tmp_path / "storage")
    second_path = scene.visual.media_path
    second_layers = {layer.role: layer.media_path for layer in scene.visual.layers}
    assert first_path == second_path  # unchanged environment brief reuses its cached plate
    assert first_layers["focal-subject"] != second_layers["focal-subject"]
    assert first_layers["atmosphere"] == second_layers["atmosphere"]
    assert len(generated) > 4  # changed focal prompt regenerates only the affected layer
    assert len(scene.visual.layers) == 3  # environment is the base plate, not a duplicate overlay
    assert all(layer.role != "environment" for layer in scene.visual.layers)
    from engine.models import VisualLayerSpec
    assert all(isinstance(layer, VisualLayerSpec) for layer in scene.visual.layers)
    assert all(layer.media_path for layer in scene.visual.layers)
    assert (tmp_path / "public" / first_path).is_file()
    assert (tmp_path / "public" / second_path).is_file()