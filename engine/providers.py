"""Provider adapters for free-first visual generation and explicitly opted-in video APIs."""
from __future__ import annotations

import base64
import json
import os
import time
import urllib.parse
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def _request(url: str, *, method: str = "GET", payload: dict | None = None,
             headers: dict | None = None, timeout: int = 120) -> tuple[dict | bytes, str]:
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(url, data=body, headers=headers or {}, method=method)
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read()
            content_type = response.headers.get("Content-Type", "")
    except HTTPError as exc:
        # Do not include request headers or credentials in exceptions.
        detail = exc.read(1200).decode("utf-8", errors="replace")
        raise RuntimeError(f"Provider returned HTTP {exc.code}: {detail}") from None
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"Provider request failed: {type(exc).__name__}") from None
    if "json" in content_type or raw[:1] in (b"{", b"["):
        try:
            return json.loads(raw.decode("utf-8")), content_type
        except (UnicodeDecodeError, json.JSONDecodeError):
            pass
    return raw, content_type


class CloudflareImageProvider:
    """Cloudflare Workers AI FLUX image generation."""
    def __init__(self):
        self.account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID", "")
        self.token = os.getenv("CLOUDFLARE_API_TOKEN", "")
        self.model = os.getenv("CLOUDFLARE_IMAGE_MODEL", "@cf/black-forest-labs/flux-1-schnell")

    def generate(self, prompt: str, output_path: Path) -> Path:
        if not self.account_id or not self.token:
            raise RuntimeError("Cloudflare account ID/token is not configured")
        url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{self.model}"
        result, _ = _request(url, method="POST", payload={"prompt": prompt},
            headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"},
            timeout=180)
        if not isinstance(result, dict) or not result.get("success", True):
            raise RuntimeError("Cloudflare image generation failed")
        image = (result.get("result") or {}).get("image")
        if not image:
            raise RuntimeError("Cloudflare returned no image data")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(base64.b64decode(image))
        return output_path


class AIHordeImageProvider:
    """AI Horde asynchronous community image generation fallback."""
    def __init__(self):
        self.api_key = os.getenv("AI_HORDE_API_KEY", "0000000000")
        self.base = os.getenv("AI_HORDE_API_BASE", "https://aihorde.net/api/v2").rstrip("/")
        self.wait_seconds = int(os.getenv("AI_HORDE_MAX_WAIT_SECONDS", "900"))

    def generate(self, prompt: str, output_path: Path) -> Path:
        headers = {"apikey": self.api_key, "Client-Agent": "new-MVP:1.0:github.com/21peroot/new-MVP",
                   "Content-Type": "application/json"}
        submitted, _ = _request(self.base + "/generate/async", method="POST",
            payload={"prompt": prompt, "params": {"n": 1, "steps": 25, "width": 1024,
                     "height": 1024, "sampler_name": "k_euler_a"}}, headers=headers, timeout=60)
        job_id = submitted.get("id") if isinstance(submitted, dict) else None
        if not job_id:
            raise RuntimeError("AI Horde did not return a generation ID")
        deadline = time.monotonic() + self.wait_seconds
        while time.monotonic() < deadline:
            status, _ = _request(f"{self.base}/generate/status/{job_id}", headers=headers, timeout=45)
            if isinstance(status, dict) and status.get("done"):
                generations = status.get("generations") or []
                if not generations:
                    raise RuntimeError("AI Horde completed without an image")
                img_url = generations[0].get("img")
                if not img_url:
                    raise RuntimeError("AI Horde response did not contain an image URL")
                image, content_type = _request(img_url, timeout=120)
                if not isinstance(image, bytes):
                    raise RuntimeError("AI Horde image download returned JSON instead of bytes")
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(image)
                return output_path
            if isinstance(status, dict) and status.get("faulted"):
                raise RuntimeError("AI Horde generation failed")
            time.sleep(5)
        raise TimeoutError("AI Horde generation exceeded configured wait limit")


class FreeFirstImageRouter:
    """Cloudflare -> AI Horde. Paid image providers are deliberately not auto-invoked."""
    def __init__(self):
        self.providers = [CloudflareImageProvider(), AIHordeImageProvider()]

    def generate(self, prompt: str, output_path: Path) -> Path:
        errors = []
        for provider in self.providers:
            try:
                return provider.generate(prompt, output_path)
            except Exception as exc:
                errors.append(f"{type(provider).__name__}: {exc}")
        raise RuntimeError("All free image providers failed. Use approved library/procedural assets. " +
                           " | ".join(errors))


class _PaidVideoBase:
    def _require_opt_in(self, flag: str):
        if os.getenv("ENABLE_PAID_GENERATION", "false").lower() not in ("1", "true", "yes"):
            raise PermissionError("Paid generation is disabled. Set ENABLE_PAID_GENERATION=true explicitly.")
        if os.getenv(flag, "false").lower() not in ("1", "true", "yes"):
            raise PermissionError(f"{flag}=true is required for this provider.")
        cap = float(os.getenv("PAID_GENERATION_MAX_USD", "0"))
        if cap <= 0:
            raise PermissionError("PAID_GENERATION_MAX_USD must be greater than zero for paid generation.")


class KlingVideoProvider(_PaidVideoBase):
    """Kling text-to-video task API. Charges may apply; explicit opt-in required."""
    def __init__(self):
        self.token = os.getenv("KLING_API_KEY", "")
        self.base = os.getenv("KLING_API_BASE", "https://api-singapore.klingai.com").rstrip("/")
        self.model = os.getenv("KLING_VIDEO_MODEL", "kling-4.0")

    def generate(self, prompt: str, output_path: Path, duration: int = 5) -> Path:
        self._require_opt_in("ENABLE_KLING")
        if not self.token:
            raise RuntimeError("KLING_API_KEY is not configured")
        payload = {"prompt": prompt, "settings": {"resolution": "1080p", "aspect_ratio": "9:16",
                   "duration": duration, "audio": "off", "multi_shot": False},
                   "options": {"watermark_info": {"enabled": False}}}
        created, _ = _request(f"{self.base}/text-to-video/{self.model}", method="POST",
            payload=payload, headers={"Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"}, timeout=90)
        task_id = (created.get("data") or {}).get("id")
        if not task_id:
            raise RuntimeError("Kling did not return a task ID")
        return self._poll(task_id, output_path)

    def _poll(self, task_id: str, output_path: Path) -> Path:
        deadline = time.monotonic() + int(os.getenv("VIDEO_PROVIDER_TIMEOUT", "1800"))
        while time.monotonic() < deadline:
            result, _ = _request(f"{self.base}/tasks?task_ids={urllib.parse.quote(task_id)}",
                headers={"Authorization": f"Bearer {self.token}"}, timeout=60)
            tasks = result.get("data") or []
            task = tasks[0] if tasks else {}
            status = task.get("status")
            if status == "succeeded":
                outputs = task.get("outputs") or []
                url = next((x.get("url") for x in outputs if x.get("type") == "video"), None)
                if not url:
                    raise RuntimeError("Kling completed without a video URL")
                video, _ = _request(url, timeout=180)
                if not isinstance(video, bytes):
                    raise RuntimeError("Kling video download failed")
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(video)
                return output_path
            if status == "failed":
                raise RuntimeError("Kling video task failed")
            time.sleep(10)
        raise TimeoutError("Kling video task timed out")


class RunwayVideoProvider(_PaidVideoBase):
    """Runway image-to-video task API."""
    def __init__(self):
        self.token = os.getenv("RUNWAYML_API_SECRET", "")
        self.base = os.getenv("RUNWAY_API_BASE", "https://api.dev.runwayml.com").rstrip("/")
        self.model = os.getenv("RUNWAY_VIDEO_MODEL", "gen4_turbo")

    def generate(self, image_url: str, prompt: str, output_path: Path, duration: int = 5) -> Path:
        self._require_opt_in("ENABLE_RUNWAY")
        if not self.token:
            raise RuntimeError("RUNWAYML_API_SECRET is not configured")
        payload = {"model": self.model, "promptImage": image_url, "promptText": prompt,
                   "ratio": "720:1280", "duration": duration}
        headers = {"Authorization": f"Bearer {self.token}", "X-Runway-Version": "2024-11-06",
                   "Content-Type": "application/json"}
        created, _ = _request(self.base + "/v1/image_to_video", method="POST",
                              payload=payload, headers=headers, timeout=90)
        task_id = created.get("id")
        if not task_id:
            raise RuntimeError("Runway did not return a task ID")
        deadline = time.monotonic() + int(os.getenv("VIDEO_PROVIDER_TIMEOUT", "1800"))
        while time.monotonic() < deadline:
            task, _ = _request(f"{self.base}/v1/tasks/{urllib.parse.quote(task_id)}",
                               headers=headers, timeout=60)
            status = task.get("status")
            if status == "SUCCEEDED":
                url = (task.get("output") or [None])[0]
                if not url:
                    raise RuntimeError("Runway completed without an output URL")
                video, _ = _request(url, timeout=180)
                if not isinstance(video, bytes):
                    raise RuntimeError("Runway video download failed")
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(video)
                return output_path
            if status in ("FAILED", "CANCELED"):
                raise RuntimeError("Runway video task failed")
            time.sleep(10)
        raise TimeoutError("Runway video task timed out")


class HeyGenAvatarProvider(_PaidVideoBase):
    """HeyGen avatar presenter generation. Requires an existing avatar look and voice."""
    def __init__(self):
        self.token = os.getenv("HEYGEN_API_KEY", "")
        self.base = os.getenv("HEYGEN_API_BASE", "https://api.heygen.com").rstrip("/")

    def generate(self, script: str, output_path: Path, avatar_id: str | None = None,
                 voice_id: str | None = None) -> Path:
        self._require_opt_in("ENABLE_HEYGEN")
        if not self.token:
            raise RuntimeError("HEYGEN_API_KEY is not configured")
        avatar_id = avatar_id or os.getenv("HEYGEN_AVATAR_ID", "")
        voice_id = voice_id or os.getenv("HEYGEN_VOICE_ID", "")
        if not avatar_id or not voice_id:
            raise ValueError("HEYGEN_AVATAR_ID and HEYGEN_VOICE_ID are required")
        created, _ = _request(self.base + "/v3/videos", method="POST",
            payload={"type": "avatar", "avatar_id": avatar_id, "script": script,
                     "voice_id": voice_id, "aspect_ratio": "9:16", "resolution": "1080p"},
            headers={"x-api-key": self.token, "Content-Type": "application/json"}, timeout=90)
        video_id = (created.get("data") or {}).get("video_id") or created.get("video_id")
        if not video_id:
            raise RuntimeError("HeyGen did not return a video ID")
        deadline = time.monotonic() + int(os.getenv("VIDEO_PROVIDER_TIMEOUT", "1800"))
        while time.monotonic() < deadline:
            result, _ = _request(f"{self.base}/v3/videos/{urllib.parse.quote(video_id)}",
                headers={"x-api-key": self.token}, timeout=60)
            data = result.get("data") or result
            status = data.get("status")
            if status == "completed":
                url = data.get("video_url")
                if not url:
                    raise RuntimeError("HeyGen completed without a video URL")
                video, _ = _request(url, timeout=180)
                if not isinstance(video, bytes):
                    raise RuntimeError("HeyGen video download failed")
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(video)
                return output_path
            if status in ("failed", "error"):
                raise RuntimeError("HeyGen avatar generation failed")
            time.sleep(10)
        raise TimeoutError("HeyGen avatar task timed out")
