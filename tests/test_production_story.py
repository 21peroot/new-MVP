from pathlib import Path

from engine import cli
from engine.models import Project, VisualLayerSpec
from engine.visual_assets import plan_scene_layers


def test_panggilan_di_tengah_badai_project_is_production_shaped():
    project_path = Path(__file__).parents[1] / "examples" / "panggilan-di-tengah-badai.json"
    project = Project.model_validate_json(project_path.read_text(encoding="utf-8"))

    assert project.total_frames == 45 * 30
    assert len(project.scenes) == 6
    assert all(scene.visual.subject for scene in project.scenes)
    assert all(scene.visual.environment for scene in project.scenes)
    assert all(scene.visual.action for scene in project.scenes)
    assert all(scene.visual.mood for scene in project.scenes)
    assert all(scene.visual.weather for scene in project.scenes)


def test_prophet_scene_planner_keeps_face_constraints_in_all_generated_layers():
    project_path = Path(__file__).parents[1] / "examples" / "panggilan-di-tengah-badai.json"
    project = Project.model_validate_json(project_path.read_text(encoding="utf-8"))
    scene = next(scene for scene in project.scenes if scene.scene_id == "scene-03-panggilan")
    plans = plan_scene_layers(
        scene.scene_id,
        scene.visual.brief,
        scene.visual.prompt or scene.visual.brief,
        scene.visual.model_dump(mode="python"),
    )
    subject = next(plan for plan in plans if plan.role == "focal-subject")
    assert "face must never be visible" in subject.prompt.lower()
    assert "only from behind" in subject.prompt.lower()


def test_six_scene_visual_preparation_builds_complete_layer_stacks(tmp_path, monkeypatch):
    project_path = Path(__file__).parents[1] / "examples" / "panggilan-di-tengah-badai.json"
    project = cli.load_project(project_path)
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    monkeypatch.setenv("MAX_LAYERED_AI_ASSETS", "42")
    (tmp_path / "public").mkdir()
    generated = []

    class FakeRouter:
        def generate(self, prompt, output_path):
            generated.append(prompt)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(b"fake-image-data" * 200)
            return output_path

    monkeypatch.setattr("engine.providers.FreeFirstImageRouter", FakeRouter)
    warnings = cli._prepare_visuals(project, project.project_id, tmp_path / "storage")

    assert warnings == []
    assert len(generated) == 36
    for scene in project.scenes:
        assert scene.visual.media_path
        assert len(scene.visual.layers) == 5
        assert all(isinstance(layer, VisualLayerSpec) for layer in scene.visual.layers)
        assert all(layer.role != "environment" for layer in scene.visual.layers)
        assert (tmp_path / "public" / scene.visual.media_path).is_file()



def test_background_cutouts_apply_only_to_subject_and_support_layers(tmp_path, monkeypatch):
    project_path = Path(__file__).parents[1] / "examples" / "panggilan-di-tengah-badai.json"
    project = cli.load_project(project_path)
    project.scenes = [project.scenes[1]]
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    monkeypatch.setenv("MAX_LAYERED_AI_ASSETS", "10")
    monkeypatch.setenv("CLOUDFLARE_ENABLE_BACKGROUND_REMOVAL", "true")
    (tmp_path / "public").mkdir()

    class FakeRouter:
        def generate(self, prompt, output_path):
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(b"fake-image-data" * 200)
            return output_path

    class FakeRemover:
        def remove(self, input_path, output_path):
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(b"fake-transparent-cutout" * 100)
            return output_path

    monkeypatch.setattr("engine.providers.FreeFirstImageRouter", FakeRouter)
    monkeypatch.setattr("engine.providers.CloudflareBackgroundRemover", FakeRemover)
    warnings = cli._prepare_visuals(project, project.project_id, tmp_path / "storage")
    assert warnings == []

    layers = {layer.role: layer for layer in project.scenes[0].visual.layers}
    for role in ("focal-subject", "support-1", "support-2"):
        assert "-cutout.png" in layers[role].media_path
        assert layers[role].blend_mode == "normal"
    assert not layers["atmosphere"].media_path.endswith("-cutout.png")
    assert not layers["foreground-depth"].media_path.endswith("-cutout.png")
