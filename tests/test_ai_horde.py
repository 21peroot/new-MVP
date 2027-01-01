from unittest.mock import patch

from engine.providers import AIHordeImageProvider


def test_ai_horde_polls_check_then_fetches_full_status_once(tmp_path, monkeypatch):
    monkeypatch.setenv("AI_HORDE_API_KEY", "test-key")
    monkeypatch.setenv("AI_HORDE_MAX_WAIT_SECONDS", "10")
    image_bytes = b"\x89PNG\r\n\x1a\n" + b"fake-image-data"
    responses = [
        ({"id": "job-123"}, "application/json"),
        ({"done": True, "faulted": False}, "application/json"),
        ({"generations": [{"img": "https://images.invalid/result.png"}]}, "application/json"),
        (image_bytes, "image/png"),
    ]
    with patch("engine.providers._request", side_effect=responses) as request:
        output = AIHordeImageProvider().generate("a calm ocean", tmp_path / "ocean.png")
    assert output.read_bytes() == image_bytes
    urls = [call.args[0] for call in request.call_args_list]
    assert urls[1].endswith("/generate/check/job-123")
    assert urls[2].endswith("/generate/status/job-123")
    assert urls[3] == "https://images.invalid/result.png"
    params = request.call_args_list[0].kwargs["payload"]["params"]
    assert params["width"] == 576
    assert params["height"] == 1024


def test_ai_horde_reports_worker_fault_reason(tmp_path, monkeypatch):
    monkeypatch.setenv("AI_HORDE_API_KEY", "test-key")
    monkeypatch.setenv("AI_HORDE_MAX_WAIT_SECONDS", "10")
    responses = [
        ({"id": "job-fault"}, "application/json"),
        ({"done": True, "faulted": True, "fault_reason": "worker_generation_error"}, "application/json"),
    ]
    with patch("engine.providers._request", side_effect=responses):
        import pytest
        with pytest.raises(RuntimeError, match="worker_generation_error"):
            AIHordeImageProvider().generate("stormy sea", tmp_path / "fault.png")


def test_ai_horde_preserves_webp_extension(tmp_path, monkeypatch):
    monkeypatch.setenv("AI_HORDE_API_KEY", "test-key")
    monkeypatch.setenv("AI_HORDE_MAX_WAIT_SECONDS", "10")
    webp = b"RIFF" + b"\x10\x00\x00\x00" + b"WEBP" + b"fake-webp-data"
    responses = [
        ({"id": "job-webp"}, "application/json"),
        ({"done": True, "faulted": False}, "application/json"),
        ({"generations": [{"img": "https://images.invalid/result.webp"}]}, "application/json"),
        (webp, "image/webp"),
    ]
    with patch("engine.providers._request", side_effect=responses):
        output = AIHordeImageProvider().generate("a misty forest", tmp_path / "forest.png")
    assert output.suffix == ".webp"
    assert output.read_bytes() == webp
