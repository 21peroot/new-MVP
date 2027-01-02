from pathlib import Path
from engine.models import Project
from engine.subtitles import create_scene_subtitles

def test_scene_subtitles_have_expected_timecodes(tmp_path: Path):
    project = Project.model_validate({
      "project_id":"subtitle-test","title":"Test","approval":{"script":"approved"},
      "scenes":[
        {"scene_id":"a","duration_frames":30,"narration":"Halo dunia","visual":{"brief":"x"}},
        {"scene_id":"b","duration_frames":60,"narration":"Ini scene kedua","visual":{"brief":"y"}}
      ]
    })
    target = create_scene_subtitles(project, tmp_path / "draft.srt")
    text = target.read_text(encoding="utf-8")
    assert "00:00:00,000 --> 00:00:01,000" in text
    assert "00:00:01,000 --> 00:00:03,000" in text


def test_word_highlight_cues_export_word_synchronized_srt(tmp_path: Path):
    project = Project.model_validate({
        "project_id": "word-highlight-test",
        "title": "Word Highlight",
        "approval": {"script": "approved"},
        "scenes": [{
            "scene_id": "s1",
            "duration_frames": 90,
            "narration": "Musa berjalan perlahan",
            "narration_cues": [
                {"start_frame": 0, "end_frame": 12, "text": "Musa berjalan", "highlight": "Musa"},
                {"start_frame": 12, "end_frame": 30, "text": "Musa berjalan", "highlight": "berjalan"},
            ],
            "visual": {"brief": "Two travelers"},
        }],
    })
    target = create_scene_subtitles(project, tmp_path / "words.srt")
    content = target.read_text(encoding="utf-8")
    assert "00:00:00,000 --> 00:00:00,400" in content
    assert "Musa" in content
    assert "berjalan" in content
