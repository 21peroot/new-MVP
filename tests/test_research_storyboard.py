import pytest
from engine.research import ResearchPacket, validate_publication_research
from engine.script import ScriptDraft
from engine.storyboard import compile_storyboard

def test_research_requires_human_verification():
    packet = ResearchPacket.model_validate({
      "topic":"Example","claims":[{"claim_id":"c1","text":"A factual statement.","verification_status":"needs_review",
      "sources":[{"title":"Source","publisher":"Publisher","url":"https://example.org","accessed_at":"2027-01-01T00:00:00Z","support_note":"Supports this claim."}]}]
    })
    with pytest.raises(ValueError):
        validate_publication_research(packet)

def test_storyboard_compiler_allocates_exact_frames():
    script = ScriptDraft.model_validate({
      "title":"Test","target_duration_seconds":45,"approval_status":"approved",
      "sections":[
        {"section":"hook","narration":"Question hook","visual_direction":"Opening"},
        {"section":"body","narration":"Explain the key idea clearly","visual_direction":"Main scene"},
        {"section":"closing","narration":"Summarize the insight","visual_direction":"Closing"}
      ]
    })
    project = compile_storyboard(script, "test")
    assert project.total_frames == 1350
    assert len(project.scenes) == 3
    assert all(scene.visual.mode == "ai" for scene in project.scenes)