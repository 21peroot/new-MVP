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