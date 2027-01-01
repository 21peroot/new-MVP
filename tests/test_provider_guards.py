import pytest
from engine.providers import KlingVideoProvider


def test_paid_video_provider_is_disabled_by_default(monkeypatch, tmp_path):
    monkeypatch.delenv("ENABLE_PAID_GENERATION", raising=False)
    monkeypatch.delenv("ENABLE_KLING", raising=False)
    with pytest.raises(PermissionError, match="Paid generation is disabled"):
        KlingVideoProvider().generate("cinematic test", tmp_path / "clip.mp4")