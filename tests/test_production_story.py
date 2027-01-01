from pathlib import Path

from engine import cli
from engine.models import Project
from engine.visual_assets import plan_scene_layers


def test_panggilan_di_tengah_badai_project_is_production_shaped():
    project_path = Path(__file__).parents[1] / "examples" / "panggilan-di-tengah-badai.json"
    project = Project.model_validate_json(project_path.read_text(encoding="utf-8"))

    assert project.total_frames - 5 * 24 == 45 * 30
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


def test_six_scene_visual_preparation_uses_tsx_without_image_provider_calls(tmp_path, monkeypatch):
    project_path = Path(__file__).parents[1] / "examples" / "panggilan-di-tengah-badai.json"
    project = cli.load_project(project_path)
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    (tmp_path / "public").mkdir()

    class ForbiddenRouter:
        def __init__(self):
            raise AssertionError("TSX-authored project must not initialize an image provider")

    monkeypatch.setattr("engine.providers.FreeFirstImageRouter", ForbiddenRouter)
    warnings = cli._prepare_visuals(project, project.project_id, tmp_path / "storage")

    assert warnings == []
    for scene in project.scenes:
        assert scene.visual.mode == "procedural"
        assert scene.visual.media_path is None
        assert scene.visual.layers == []


def test_background_cutouts_apply_only_to_subject_and_support_layers(tmp_path, monkeypatch):
    project_path = Path(__file__).parents[1] / "examples" / "panggilan-di-tengah-badai.json"
    project = cli.load_project(project_path)
    project.scenes = [project.scenes[1]]
    project.scenes[0].visual.mode = "ai"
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



def test_api_yang_menjadi_dingin_is_a_six_scene_45_second_production():
    project_path = Path(__file__).parents[1] / "examples" / "api-yang-menjadi-dingin.json"
    project = Project.model_validate_json(project_path.read_text(encoding="utf-8"))

    assert project.project_id == "api-yang-menjadi-dingin"
    assert project.title == "Api yang Menjadi Dingin"
    assert project.total_frames == 49 * 30
    assert project.total_frames == 49 * 30
    assert project.timeline_frames == 45 * 30
    assert len(project.scenes) == 6
    assert all(scene.visual.mode == "procedural" for scene in project.scenes)
    assert all(scene.visual.subject and scene.visual.environment and scene.visual.action for scene in project.scenes)
    assert all(scene.transition_out == "fade" for scene in project.scenes[:-1])
    assert project.scenes[-1].transition_out == "cut"

    prophet_scene_ids = {
        "scene-04-nabi-ibrahim-di-hadapan-api",
        "scene-05-mukjizat-api-dingin",
        "scene-06-keselamatan-ibrahim",
    }
    prophet_scenes = [scene for scene in project.scenes if scene.scene_id in prophet_scene_ids]
    assert len(prophet_scenes) == 3
    for scene in prophet_scenes:
        constraints = " ".join(scene.visual.visual_constraints).lower()
        assert "wajah" in constraints
        assert "belakang" in constraints


def test_api_yang_menjadi_dingin_uses_dedicated_tsx_without_image_provider_calls(tmp_path, monkeypatch):
    project_path = Path(__file__).parents[1] / "examples" / "api-yang-menjadi-dingin.json"
    project = cli.load_project(project_path)
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    (tmp_path / "public").mkdir()

    class ForbiddenRouter:
        def __init__(self):
            raise AssertionError("Dedicated TSX artwork must not initialize an image provider")

    monkeypatch.setattr("engine.providers.FreeFirstImageRouter", ForbiddenRouter)
    warnings = cli._prepare_visuals(project, project.project_id, tmp_path / "storage")

    assert warnings == []
    assert all(scene.visual.mode == "procedural" for scene in project.scenes)
    assert all(scene.visual.media_path is None and scene.visual.layers == [] for scene in project.scenes)



def test_api_yang_menjadi_dingin_artwork_crossfades_fire_into_cool_safety():
    artwork_path = Path(__file__).parents[1] / "src" / "remotion" / "ApiYangMenjadiDinginArtwork.tsx"
    source = artwork_path.read_text(encoding="utf-8")
    assert 'sceneId === "scene-05-mukjizat-api-dingin"' in source
    assert 'sceneId === "scene-06-keselamatan-ibrahim"' in source
    assert "const cooling = miracle ? Math.min(1, Math.max(0, frame / 190))" in source
    assert "opacity={1 - cooling}" in source
    assert "opacity={cooling}" in source
    assert "<IbrahimSilhouette frame={frame} safe/>" in source
