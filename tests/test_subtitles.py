from pathlib import Path

from engine.models import Project
from engine.subtitles import create_scene_subtitles


def test_scene_subtitles_have_expected_timecodes(tmp_path: Path):
    project = Project.model_validate({
        "project_id": "subtitle-test",
        "title": "Test",
        "approval": {"script": "approved"},
        "scenes": [
            {"scene_id": "a", "duration_frames": 30, "narration": "Halo dunia",
             "visual": {"brief": "x"}},
            {"scene_id": "b", "duration_frames": 60, "narration": "Ini scene kedua",
             "visual": {"brief": "y"}},
        ],
    })
    target = create_scene_subtitles(project, tmp_path / "draft.srt")
    text = target.read_text(encoding="utf-8")
    assert "00:00:00,000 --> 00:00:01,000" in text
    assert "00:00:01,000 --> 00:00:03,000" in text


def test_srt_chunks_match_renderer_seven_word_caption_groups(tmp_path: Path):
    narration = "Satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas dua belas tiga belas empat belas"
    project = Project.model_validate({
        "project_id": "subtitle-chunks",
        "title": "Test",
        "approval": {"script": "approved"},
        "scenes": [{
            "scene_id": "a",
            "duration_frames": 120,
            "narration": narration,
            "visual": {"brief": "x"},
        }],
    })
    text = create_scene_subtitles(project, tmp_path / "chunks.srt").read_text(encoding="utf-8")
    assert "Satu dua tiga empat lima enam tujuh" in text
    assert "delapan sembilan sepuluh sebelas dua belas tiga" in text
    assert "belas empat belas" in text
    assert "00:00:00,000 --> 00:00:01,333" in text
    assert "00:00:01,333 --> 00:00:02,667" in text
    assert "00:00:02,667 --> 00:00:04,000" in text



def test_subtitle_timeline_accounts_for_fade_overlaps(tmp_path):
    data = {
        "project_id": "subtitle-overlap",
        "title": "Subtitle overlap",
        "approval": {"script": "approved"},
        "scenes": [
            {"scene_id": "s1", "duration_frames": 120, "narration": "Adegan pertama.",
             "transition_out": "fade", "visual": {"mode": "procedural", "brief": "first"}},
            {"scene_id": "s2", "duration_frames": 120, "narration": "Adegan kedua.",
             "transition_out": "cut", "visual": {"mode": "procedural", "brief": "second"}},
        ],
    }
    from engine.models import Project
    project = Project.model_validate(data)
    output = create_scene_subtitles(project, tmp_path / "story.srt")
    content = output.read_text(encoding="utf-8")
    assert "00:00:03,200 --> 00:00:07,200" in content



def test_audio_aligned_narration_cues_drive_srt_timecodes(tmp_path: Path):
    project = Project.model_validate({
        "project_id": "subtitle-audio-aligned",
        "title": "Audio aligned",
        "approval": {"script": "approved"},
        "scenes": [{
            "scene_id": "a",
            "duration_frames": 150,
            "narration": "Kalimat pertama berlanjut kalimat kedua",
            "narration_cues": [
                {"start_frame": 0, "end_frame": 36, "text": "Kalimat pertama"},
                {"start_frame": 36, "end_frame": 150, "text": "berlanjut kalimat kedua"},
            ],
            "visual": {"brief": "x"},
        }],
    })
    content = create_scene_subtitles(project, tmp_path / "aligned.srt").read_text(encoding="utf-8")
    assert "00:00:00,000 --> 00:00:01,200" in content
    assert "Kalimat pertama" in content
    assert "00:00:01,200 --> 00:00:05,000" in content
    assert "berlanjut kalimat kedua" in content
