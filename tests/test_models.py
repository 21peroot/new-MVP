import pytest
from pydantic import ValidationError
from engine.models import Project

def sample():
    return {"project_id":"test","title":"Test","approval":{"script":"approved"},
      "scenes":[{"scene_id":"s1","duration_frames":1350,
      "visual":{"mode":"procedural","brief":"test"}}]}

def test_project_frame_total():
    assert Project.model_validate(sample()).total_frames == 1350

def test_script_approval_required():
    data = sample()
    data["approval"] = {"script":"pending"}
    with pytest.raises(ValidationError):
        Project.model_validate(data)

def test_duplicate_scene_ids_rejected():
    data = sample()
    data["scenes"].append(data["scenes"][0])
    with pytest.raises(ValidationError):
        Project.model_validate(data)

def test_project_id_path_traversal_is_rejected():
    data = sample()
    data["project_id"] = "../outside"
    with pytest.raises(ValidationError):
        Project.model_validate(data)


def test_audio_cue_contract_validates_volume_and_timing_fields():
    data = sample()
    data["scenes"][0]["audio_cues"] = [{"media_path": "audio/whoosh.wav", "start_frame": 12, "duration_frames": 24, "volume": 0.5}]
    project = Project.model_validate(data)
    assert project.scenes[0].audio_cues[0].start_frame == 12
    data["scenes"][0]["audio_cues"][0]["volume"] = 1.5
    with pytest.raises(ValidationError):
        Project.model_validate(data)

def test_visual_layers_accept_independent_motion_and_layout():
    data = sample()
    data["scenes"][0]["visual"]["layers"] = [
        {"media_path": "ai/ark-cutout.png", "role": "subject", "x": 8, "y": 24,
         "width": 84, "height": 58, "opacity": 0.95, "z_index": 3, "movement": "drift", "blend_mode": "screen"},
        {"media_path": "ai/fog-overlay.png", "role": "atmosphere", "width": 120,
         "height": 100, "opacity": 0.4, "z_index": 5, "movement": "rise"},
    ]
    project = Project.model_validate(data)
    assert project.scenes[0].visual.layers[0].movement == "drift"
    assert project.scenes[0].visual.layers[1].z_index == 5
    assert project.scenes[0].visual.composition == "layered"
    assert project.scenes[0].visual.layers[0].blend_mode == "screen"


def test_visual_layer_rejects_invalid_opacity_and_dimensions():
    data = sample()
    data["scenes"][0]["visual"]["layers"] = [
        {"media_path": "ai/overlay.png", "opacity": 1.5}
    ]
    with pytest.raises(ValidationError):
        Project.model_validate(data)
    data["scenes"][0]["visual"]["layers"][0]["opacity"] = 0.5
    data["scenes"][0]["visual"]["layers"][0]["width"] = 0
    with pytest.raises(ValidationError):
        Project.model_validate(data)


def test_visual_layer_accepts_cloud_drift_and_lightning_motion():
    data = sample()
    data["scenes"][0]["visual"]["layers"] = [
        {"media_path": "test-assets/storm-clouds.svg", "movement": "cloud_drift"},
        {"media_path": "test-assets/lightning-bolt.svg", "movement": "lightning"},
    ]
    project = Project.model_validate(data)
    assert [layer.movement for layer in project.scenes[0].visual.layers] == ["cloud_drift", "lightning"]



def test_timeline_expands_to_narration_duration_without_changing_scene_proportions():
    data = sample()
    data["scenes"] = [
        {"scene_id": "s1", "duration_frames": 300, "transition_out": "fade",
         "visual": {"mode": "procedural", "brief": "first"}},
        {"scene_id": "s2", "duration_frames": 600,
         "visual": {"mode": "procedural", "brief": "second"}},
    ]
    project = Project.model_validate(data)
    project.fit_timeline_to_audio(60.0)
    assert project.timeline_frames == 1800
    assert sum(scene.duration_frames for scene in project.scenes) == 1824
    assert project.scenes[0].duration_frames == 608
    assert project.scenes[1].duration_frames == 1216


def test_timeline_can_shrink_to_shorter_narration():
    data = sample()
    data["scenes"] = [
        {"scene_id": "s1", "duration_frames": 600, "transition_out": "fade",
         "visual": {"mode": "procedural", "brief": "first"}},
        {"scene_id": "s2", "duration_frames": 600,
         "visual": {"mode": "procedural", "brief": "second"}},
    ]
    project = Project.model_validate(data)
    project.fit_timeline_to_audio(20.0)
    assert project.timeline_frames == 600
