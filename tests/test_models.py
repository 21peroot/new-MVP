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
