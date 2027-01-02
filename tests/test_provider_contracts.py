import base64
from unittest.mock import patch

import pytest

from engine.providers import CloudflareBackgroundRemover, CloudflareImageProvider, FreeFirstImageRouter, KlingVideoProvider, RunwayVideoProvider


def test_cloudflare_uses_current_unified_request_and_accepts_image_bytes(tmp_path, monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "account")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "token")
    png = b"\x89PNG\r\n\x1a\n" + b"x" * 20
    seen = {}

    def fake_request(url, **kwargs):
        seen["url"] = url
        seen.update(kwargs)
        return {"success": True, "result": {"image": base64.b64encode(png).decode()}}, "application/json"

    with patch("engine.providers._request", side_effect=fake_request):
        output = CloudflareImageProvider().generate("vertical test", tmp_path / "scene.png")

    assert output.read_bytes() == png
    assert seen["url"].endswith("/accounts/account/ai/run/@cf/black-forest-labs/flux-1-schnell")
    assert seen["payload"] == {"prompt": "vertical test", "steps": 4}


def test_runway_request_includes_required_first_frame_position(tmp_path, monkeypatch):
    monkeypatch.setenv("ENABLE_PAID_GENERATION", "true")
    monkeypatch.setenv("ENABLE_RUNWAY", "true")
    monkeypatch.setenv("PAID_GENERATION_MAX_USD", "1")
    monkeypatch.setenv("RUNWAYML_API_SECRET", "test-token")
    calls = []

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        if url.endswith("/v1/image_to_video"):
            return {"id": "task-1"}, "application/json"
        if "/v1/tasks/" in url:
            return {"status": "SUCCEEDED", "output": ["https://video.invalid/out.mp4"]}, "application/json"
        return b"video-bytes", "video/mp4"

    with patch("engine.providers._request", side_effect=fake_request):
        output = RunwayVideoProvider().generate("https://image.invalid/a.png", "slow zoom", tmp_path / "clip.mp4")

    assert output.read_bytes() == b"video-bytes"
    payload = calls[0][1]["payload"]
    assert payload["position"] == "first"
    assert payload["duration"] == 5
    assert calls[0][1]["headers"]["X-Runway-Version"] == "2024-11-06"


def test_runway_rejects_duration_outside_api_bounds(monkeypatch, tmp_path):
    monkeypatch.setenv("ENABLE_PAID_GENERATION", "true")
    monkeypatch.setenv("ENABLE_RUNWAY", "true")
    monkeypatch.setenv("PAID_GENERATION_MAX_USD", "1")
    monkeypatch.setenv("RUNWAYML_API_SECRET", "test-token")
    with pytest.raises(ValueError, match="between 2 and 10"):
        RunwayVideoProvider().generate("https://image.invalid/a.png", "test", tmp_path / "x.mp4", 11)


def test_kling_polls_current_task_endpoint_and_extracts_task_result(tmp_path, monkeypatch):
    monkeypatch.setenv("ENABLE_PAID_GENERATION", "true")
    monkeypatch.setenv("ENABLE_KLING", "true")
    monkeypatch.setenv("PAID_GENERATION_MAX_USD", "1")
    monkeypatch.setenv("KLING_API_KEY", "test-token")
    calls = []

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        if "/text-to-video/" in url:
            return {"data": {"id": "task-2"}}, "application/json"
        if "/tasks?task_ids=" in url:
            return {"data": [{"status": "succeeded", "task_result": {"videos": [{"url": "https://video.invalid/kling.mp4"}]}}]}, "application/json"
        return b"video-bytes", "video/mp4"

    with patch("engine.providers._request", side_effect=fake_request):
        output = KlingVideoProvider().generate("cinematic prompt", tmp_path / "kling.mp4", 5)

    assert output.read_bytes() == b"video-bytes"
    assert any("/tasks?task_ids=task-2" in url for url, _ in calls)


def test_cloudflare_downloads_image_url_result(tmp_path, monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "account")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "token")
    png = b"\x89PNG\r\n\x1a\n" + b"y" * 20

    def fake_request(url, **kwargs):
        if url.endswith("/ai/run"):
            return {"success": True, "result": {"image": "https://images.invalid/result.png"}}, "application/json"
        return png, "image/png"

    with patch("engine.providers._request", side_effect=fake_request):
        output = CloudflareImageProvider().generate("image URL result", tmp_path / "scene.png")
    assert output.read_bytes() == png


def test_heygen_avatar_request_matches_v3_contract(tmp_path, monkeypatch):
    from engine.providers import HeyGenAvatarProvider

    monkeypatch.setenv("ENABLE_PAID_GENERATION", "true")
    monkeypatch.setenv("ENABLE_HEYGEN", "true")
    monkeypatch.setenv("PAID_GENERATION_MAX_USD", "1")
    monkeypatch.setenv("HEYGEN_API_KEY", "test-token")
    calls = []

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        if url.endswith("/v3/videos"):
            return {"data": {"video_id": "heygen-1", "status": "waiting"}}, "application/json"
        if url.endswith("/v3/videos/heygen-1"):
            return {"data": {"status": "completed", "video_url": "https://video.invalid/heygen.mp4"}}, "application/json"
        return b"video-bytes", "video/mp4"

    with patch("engine.providers._request", side_effect=fake_request):
        output = HeyGenAvatarProvider().generate("Halo Indonesia", tmp_path / "presenter.mp4", "avatar-1", "voice-1")

    assert output.read_bytes() == b"video-bytes"
    payload = calls[0][1]["payload"]
    assert payload["type"] == "avatar"
    assert payload["avatar_id"] == "avatar-1"
    assert payload["script"] == "Halo Indonesia"
    assert payload["voice_id"] == "voice-1"
    assert payload["aspect_ratio"] == "9:16"
    assert calls[0][1]["headers"]["x-api-key"] == "test-token"

def test_cloudflare_keeps_jpeg_extension_for_jpeg_response(tmp_path, monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "account")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "token")
    jpeg = b"\xff\xd8\xff" + b"fake-jpeg-data"
    with patch("engine.providers._request", return_value=({"success": True, "result": {
        "image": base64.b64encode(jpeg).decode()
    }}, "application/json")):
        output = CloudflareImageProvider().generate("test", tmp_path / "scene.png")
    assert output.suffix == ".jpg"
    assert output.read_bytes() == jpeg


def test_image_provider_order_can_isolate_cloudflare(monkeypatch):
    monkeypatch.setenv("IMAGE_PROVIDER_ORDER", "cloudflare")
    router = FreeFirstImageRouter()
    assert len(router.providers) == 1
    assert isinstance(router.providers[0], CloudflareImageProvider)


def test_cloudflare_keeps_webp_extension_for_webp_response(tmp_path, monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "account")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "token")
    webp = b"RIFF" + bytes([16, 0, 0, 0]) + b"WEBP" + b"fake-webp-data"
    with patch("engine.providers._request", return_value=({"success": True, "result": {
        "image": base64.b64encode(webp).decode()
    }}, "application/json")):
        output = CloudflareImageProvider().generate("test", tmp_path / "scene.png")
    assert output.suffix == ".webp"
    assert output.read_bytes() == webp


def test_cloudflare_rejects_malformed_riff_image(tmp_path, monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "account")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "token")
    malformed = b"RIFF" + b"\x10\x00\x00\x00" + b"NOPE" + b"not-webp"
    with patch("engine.providers._request", return_value=({"success": True, "result": {
        "image": base64.b64encode(malformed).decode()
    }}, "application/json")):
        with pytest.raises(RuntimeError, match="recognized PNG, JPEG or WebP"):
            CloudflareImageProvider().generate("test", tmp_path / "scene.png")



def test_image_dimensions_reject_non_vertical_or_unsupported_sizes(monkeypatch):
    from engine.providers import _image_dimensions

    monkeypatch.setenv("IMAGE_GENERATION_WIDTH", "1024")
    monkeypatch.setenv("IMAGE_GENERATION_HEIGHT", "1024")
    with pytest.raises(ValueError, match="9:16"):
        _image_dimensions()

    monkeypatch.setenv("IMAGE_GENERATION_WIDTH", "641")
    monkeypatch.setenv("IMAGE_GENERATION_HEIGHT", "1152")
    with pytest.raises(ValueError, match="multiples of 64"):
        _image_dimensions()



def _png_with_color_type(color_type: int) -> bytes:
    return (
        b"\x89PNG\r\n\x1a\n"
        + b"\x00\x00\x00\x0dIHDR"
        + b"\x00\x00\x02\x80\x00\x00\x04\x80"
        + bytes([8, color_type, 0, 0, 0])
        + b"\x00\x00\x00\x00"
    )


def test_cloudflare_background_removal_returns_transparent_png(tmp_path, monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "account")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "token")
    source = tmp_path / "source.png"
    source.write_bytes(_png_with_color_type(2))
    cutout = _png_with_color_type(6)
    seen = []

    def fake_request(url, **kwargs):
        seen.append((url, kwargs))
        if url.endswith("/ai/run"):
            return {"result": {"image": "https://images.invalid/cutout.png"}}, "application/json"
        return cutout, "image/png"

    with patch("engine.providers._request", side_effect=fake_request):
        output = CloudflareBackgroundRemover().remove(source, tmp_path / "cutout.png")

    assert output.read_bytes() == cutout
    assert len(seen) == 2
    assert seen[0][0].endswith("/accounts/account/ai/run")
    payload = seen[0][1]["payload"]
    assert payload["model"] == "bria/rmbg-3.0"
    assert payload["input"]["image"].startswith("data:image/png;base64,")
    assert payload["input"]["preserve_alpha"] is True


def test_cloudflare_background_removal_rejects_opaque_result(tmp_path, monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "account")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "token")
    source = tmp_path / "source.png"
    source.write_bytes(_png_with_color_type(2))
    opaque = _png_with_color_type(2)
    with patch("engine.providers._request", side_effect=[
        ({"result": {"image": "https://images.invalid/opaque.png"}}, "application/json"),
        (opaque, "image/png"),
    ]):
        with pytest.raises(RuntimeError, match="transparent PNG cutout"):
            CloudflareBackgroundRemover().remove(source, tmp_path / "cutout.png")
