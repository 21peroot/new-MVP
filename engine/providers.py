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


def _image_dimensions() -> tuple[int, int]:
    """Return validated 9:16 generation dimensions within common provider limits."""
    width = int(os.getenv("IMAGE_GENERATION_WIDTH", "576"))
    height = int(os.getenv("IMAGE_GENERATION_HEIGHT", "1024"))
    if not (512 <= width <= 2048 and 512 <= height <= 2048):
        raise ValueError("Image generation dimensions must be between 512 and 2048 pixels")
    if width % 64 or height % 64:
        raise ValueError("Image generation dimensions must be multiples of 64")
    if abs(width / height - 9 / 16) > 0.01:
        raise ValueError("Image generation dimensions must use a 9:16 aspect ratio")
    return width, height


def _image_suffix(image_bytes: bytes) -> str:
    """Return a supported image suffix only when the file signature is valid."""
    if image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if image_bytes.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if image_bytes.startswith(b"RIFF") and len(image_bytes) >= 12 and image_bytes[8:12] == b"WEBP":
        return ".webp"
    raise RuntimeError("Provider response is not a recognized PNG, JPEG or WebP image")


def _request(url: str, *, method: str = "GET", payload: dict | None = None,
             headers: dict | None = None, timeout: int = 120) -> tuple[dict | bytes, str]:
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(url, data=body, headers=headers or {}, method=method)
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read()
            content_type = response.headers.get("Content-Type", "")
    except HTTPError as exc:
        # Only expose bounded structured diagnostics, never raw response bodies.
        detail = ""
        try:
            data = json.loads(exc.read(16_384).decode("utf-8"))
            errors = data.get("errors", []) if isinstance(data, dict) else []
            if errors and isinstance(errors[0], dict):
                code = errors[0].get("code")
                message = " ".join(str(errors[0].get("message", "")).split())
                sensitive = any(x in message.lower() for x in ("bearer ", "token", "api_key", "apikey", "authorization"))
                if message and not sensitive:
                    detail = f" ({code}: {message[:180]})" if code is not None else f" ({message[:180]})"
                elif code is not None:
                    detail = f" (provider code {code})"
        except (UnicodeDecodeError, json.JSONDecodeError, AttributeError, TypeError):
            pass
        raise RuntimeError(f"Provider returned HTTP {exc.code}{detail}") from None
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
        # FLUX.1 Schnell uses a model-specific endpoint and accepts prompt + steps.
        model_path = urllib.parse.quote(self.model, safe="@/")
        url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{model_path}"
        steps = max(1, min(8, int(os.getenv("CLOUDFLARE_IMAGE_STEPS", "4"))))
        # FLUX.1 Schnell has a closed input schema: prompt + steps only.
        # It rejects width/height (HTTP 400 / code 5006); portrait framing is
        # handled downstream by the scene compositor rather than the model API.
        result, content_type = _request(url, method="POST",
            payload={"prompt": prompt, "steps": steps},
            headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"},
            timeout=180)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(result, bytes) and content_type.startswith("image/"):
            image_bytes = result
        elif isinstance(result, dict) and result.get("success", True):
            image_value = (result.get("result") or {}).get("image")
            if not image_value:
                raise RuntimeError("Cloudflare returned no image data")
            if isinstance(image_value, str) and image_value.startswith(("https://", "http://")):
                downloaded, downloaded_type = _request(image_value, timeout=120)
                if not isinstance(downloaded, bytes) or not downloaded_type.startswith("image/"):
                    raise RuntimeError("Cloudflare image URL did not return image bytes")
                image_bytes = downloaded
            else:
                image_bytes = base64.b64decode(image_value, validate=True)
        else:
            raise RuntimeError("Cloudflare image generation failed")
        # Match the extension to the actual encoded bytes, not the requested path.
        suffix = _image_suffix(image_bytes)
        actual_path = output_path if output_path.suffix.lower() == suffix else output_path.with_suffix(suffix)
        actual_path.parent.mkdir(parents=True, exist_ok=True)
        actual_path.write_bytes(image_bytes)
        return actual_path


class CloudflareBackgroundRemover:
    """Optional Bria RMBG 3.0 cutout service for isolated subject/support layers."""

    def __init__(self):
        self.account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID", "")
        self.token = os.getenv("CLOUDFLARE_API_TOKEN", "")
        self.model = os.getenv("CLOUDFLARE_BACKGROUND_REMOVAL_MODEL", "bria/rmbg-3.0")

    def remove(self, input_path: Path, output_path: Path) -> Path:
        if not self.account_id or not self.token:
            raise RuntimeError("Cloudflare credentials are required for background removal")
        image_bytes = input_path.read_bytes()
        suffix = _image_suffix(image_bytes)
        mime = {".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp"}[suffix]
        encoded = base64.b64encode(image_bytes).decode("ascii")
        # Bria RMBG 3.0 is routed through Cloudflare's Unified AI Run API.
        # Unlike model-specific Workers AI routes, this endpoint requires the
        # model identifier in the JSON body and all model inputs nested in input.
        url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run"
        result, _ = _request(
            url,
            method="POST",
            payload={
                "model": self.model,
                "input": {
                    "image": f"data:{mime};base64,{encoded}",
                    "preserve_alpha": True,
                },
            },
            headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"},
            timeout=180,
        )
        image_value = (result.get("result") or {}).get("image") if isinstance(result, dict) else None
        if not image_value:
            raise RuntimeError("Cloudflare background removal returned no cutout image")
        if isinstance(image_value, str) and image_value.startswith(("https://", "http://")):
            cutout, content_type = _request(image_value, timeout=120)
            if not isinstance(cutout, bytes) or not content_type.startswith("image/png"):
                raise RuntimeError("Cloudflare background removal URL did not return PNG bytes")
        elif isinstance(image_value, str):
            try:
                cutout = base64.b64decode(image_value.removeprefix("data:image/png;base64,"), validate=True)
            except (ValueError, TypeError) as exc:
                raise RuntimeError("Cloudflare background removal returned invalid image data") from exc
        else:
            raise RuntimeError("Cloudflare background removal returned an unsupported image format")
        if not cutout.startswith(b"\x89PNG\r\n\x1a\n") or len(cutout) < 26 or cutout[25] not in (4, 6):
            raise RuntimeError("Cloudflare background removal output is not a transparent PNG cutout")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(cutout)
        return output_path


class AIHordeImageProvider:
    """AI Horde asynchronous community image generation fallback."""
    def __init__(self):
        self.api_key = os.getenv("AI_HORDE_API_KEY", "0000000000")
        self.base = os.getenv("AI_HORDE_API_BASE", "https://aihorde.net/api/v2").rstrip("/")
        self.wait_seconds = int(os.getenv("AI_HORDE_MAX_WAIT_SECONDS", "240"))

    def generate(self, prompt: str, output_path: Path) -> Path:
        headers = {"apikey": self.api_key, "Client-Agent": "new-MVP:1.0:github.com/21peroot/new-MVP",
                   "Content-Type": "application/json"}
        width, height = _image_dimensions()
        submitted, _ = _request(self.base + "/generate/async", method="POST",
            payload={"prompt": prompt, "params": {"n": 1, "steps": 25, "width": width,
                     "height": height, "sampler_name": "k_euler_a"}}, headers=headers, timeout=60)
        job_id = submitted.get("id") if isinstance(submitted, dict) else None
        if not job_id:
            raise RuntimeError("AI Horde did not return a generation ID")
        deadline = time.monotonic() + self.wait_seconds
        while time.monotonic() < deadline:
            # The check endpoint is intended for frequent polling; the full status
            # endpoint is rate-limited and should only be fetched after completion.
            check, _ = _request(f"{self.base}/generate/check/{job_id}", headers=headers, timeout=45)
            if isinstance(check, dict) and check.get("faulted"):
                reason = check.get("fault_reason") or check.get("fault_rc") or "unspecified worker fault"
                raise RuntimeError(f"AI Horde generation faulted: {str(reason)[:160]}")
            if isinstance(check, dict) and check.get("done"):
                status, _ = _request(f"{self.base}/generate/status/{job_id}", headers=headers, timeout=45)
                generations = status.get("generations") or [] if isinstance(status, dict) else []
                if not generations:
                    raise RuntimeError("AI Horde completed without an image")
                img_url = generations[0].get("img")
                if not img_url:
                    raise RuntimeError("AI Horde response did not contain an image URL")
                image, _ = _request(img_url, timeout=120)
                if not isinstance(image, bytes):
                    raise RuntimeError("AI Horde download did not return image bytes")
                suffix = _image_suffix(image)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                actual_path = output_path if output_path.suffix.lower() == suffix else output_path.with_suffix(suffix)
                actual_path.parent.mkdir(parents=True, exist_ok=True)
                actual_path.write_bytes(image)
                return actual_path
            time.sleep(2)
        queue = ""
        if isinstance(check, dict):
            queue = (f"; queue_position={check.get('queue_position')}, "
                     f"wait_time={check.get('wait_time')}s, is_possible={check.get('is_possible')}")
        raise TimeoutError(f"AI Horde exceeded {self.wait_seconds}s wait limit{queue}")


class FreeFirstImageRouter:
    """Cloudflare -> AI Horde. Paid image providers are deliberately not auto-invoked."""
    def __init__(self):
        available = {
            "cloudflare": CloudflareImageProvider,
            "horde": AIHordeImageProvider,
        }
        order = [item.strip().lower() for item in
                 os.getenv("IMAGE_PROVIDER_ORDER", "cloudflare,horde").split(",") if item.strip()]
        unknown = [item for item in order if item not in available]
        if unknown or not order:
            raise ValueError(f"Invalid IMAGE_PROVIDER_ORDER: {', '.join(unknown) or '(empty)'}")
        self.providers = [available[item]() for item in order]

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
        self.model = os.getenv("KLING_VIDEO_MODEL", "kling-4.5-preview")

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
                task_result = task.get("task_result") or {}
                videos = task_result.get("videos") or []
                outputs = task.get("outputs") or []
                url = (videos[0].get("url") if videos else None) or next(
                    (x.get("url") for x in outputs if x.get("type") == "video"), None
                )
                if not url:
                    raise RuntimeError("Kling completed without a video URL")
                video, _ = _request(url, timeout=180)
                if not isinstance(video, bytes):
                    raise RuntimeError("Kling video download failed")
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(video)
                return output_path
            if status == "failed":
                message = task.get("message") or "unknown provider error"
                raise RuntimeError(f"Kling video task failed: {message}")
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
        if duration < 2 or duration > 10:
            raise ValueError("Runway image-to-video duration must be between 2 and 10 seconds")
        payload = {"model": self.model, "promptImage": image_url, "promptText": prompt,
                   "position": "first", "ratio": "720:1280", "duration": duration}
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
                     "voice_id": voice_id, "aspect_ratio": "9:16", "output_format": "mp4",
                     "caption": {"file_format": "srt", "style": "default"}},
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
            if status in ("failed", "error", "cancelled", "canceled"):
                failure = data.get("failure_message") or data.get("failure_code") or data.get("error") or "unknown provider error"
                raise RuntimeError(f"HeyGen avatar generation failed: {failure}")
            time.sleep(10)
        raise TimeoutError("HeyGen avatar task timed out")


class GeminiTextProvider:
    """Google AI Studio text generation adapter for ideas, research drafts and scripts.

    Research citations generated by a language model are untrusted drafts and must
    be opened and checked by a human before a claim can be approved.
    """
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "")
        self.model = os.getenv("GEMINI_TEXT_MODEL", "gemini-3.8-flash")
        self.base = os.getenv(
            "GEMINI_API_ENDPOINT", "https://generativelanguage.googleapis.com/v1beta"
        ).rstrip("/")

    def _json(self, instruction: str, schema_hint: str, tools: list[dict] | None = None) -> dict:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is required for text generation")
        prompt = (
            "Return only valid JSON. Do not use markdown fences. "
            "Never claim that sources or factual claims have been independently verified.\n\n"
            f"TASK:\n{instruction}\n\nJSON SHAPE:\n{schema_hint}"
        )
        result, _ = _request(
            f"{self.base}/interactions",
            method="POST",
            payload={
                "model": self.model,
                "store": False,
                "input": [{"type": "user_input", "content": [{"type": "text", "text": prompt}]}],
                "response_format": {"type": "text", "mime_type": "application/json"},
                **({"tools": tools} if tools else {}),
            },
            headers={"x-goog-api-key": self.api_key, "Content-Type": "application/json"},
            timeout=240,
        )
        if not isinstance(result, dict):
            raise RuntimeError("Gemini text API returned an unexpected response")
        raw = result.get("output_text", "")
        blocks = []
        grounding_citations = []
        for step in result.get("steps", []):
            if step.get("type") == "model_output":
                blocks.extend(step.get("content", []))
        for block in blocks:
            for annotation in block.get("annotations", []) or []:
                if annotation.get("type") == "url_citation" and annotation.get("url"):
                    citation = {
                        "url": annotation["url"],
                        "title": annotation.get("title", ""),
                    }
                    if citation not in grounding_citations:
                        grounding_citations.append(citation)
        if not raw:
            raw = "\n".join(
                block.get("text", "") for block in blocks if block.get("type") == "text"
            )
        # Compatibility with generateContent response fixtures.
        if not raw:
            candidates = result.get("candidates") or []
            parts = (candidates[0].get("content") or {}).get("parts") or [] if candidates else []
            raw = "".join(part.get("text", "") for part in parts)
        if not raw:
            raise RuntimeError("Gemini text API returned no JSON content")
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Gemini text API returned invalid JSON") from exc
        if not isinstance(parsed, dict):
            raise RuntimeError("Gemini text API JSON root must be an object")
        if grounding_citations:
            parsed["_grounding_citations"] = grounding_citations
        return parsed

    def generate_ideas(self, pillar: str, count: int):
        from .ideas import IdeaBatch
        if count < 1 or count > 30:
            raise ValueError("Idea count must be between 1 and 30")
        data = self._json(
            f"Buat {count} ide video pendek berbahasa Indonesia untuk pilar '{pillar}'. "
            "Target audiens Indonesia. Hindari clickbait menyesatkan. Setiap ide memiliki "
            "title, pillar, hook, angle, researchability, why_it_may_interest_viewers.",
            '{"target_audience":"Indonesia","ideas":[{"title":"...","pillar":"...",'
            '"hook":"...","angle":"...","researchability":"...",'
            '"why_it_may_interest_viewers":"..."}]}',
        )
        return IdeaBatch.model_validate(data)

    def research(self, topic: str):
        from datetime import datetime, timezone
        from urllib.parse import urlparse, urlunparse
        from .research import ResearchPacket

        data = self._json(
            f"Susun research draft berbahasa Indonesia tentang: {topic}. Gunakan Google Search "
            "untuk mencari sumber primer/otoritatif dan membuat 4-8 klaim faktual. Untuk setiap "
            "klaim, cantumkan satu atau lebih URL yang benar-benar muncul sebagai kutipan hasil "
            "Google Search. Jangan membuat URL, DOI, judul, atau penerbit. Setiap claim harus "
            "memiliki sources. Semua verification_status harus needs_review.",
            '{"topic":"...","claims":[{"claim_id":"claim-001","text":"...",'
            '"verification_status":"needs_review","reviewer_note":"", "sources":['
            '{"title":"...","publisher":"...","url":"https://...",'
            '"accessed_at":"2027-01-01T00:00:00Z","support_note":"..."}]}]}',
            tools=[{"type": "google_search"}],
        )
        citations = data.pop("_grounding_citations", [])

        def canonical_url(value: str) -> str:
            parsed = urlparse(value.strip())
            return urlunparse((parsed.scheme.lower(), parsed.netloc.lower(),
                               parsed.path.rstrip("/"), "", parsed.query, ""))

        grounded = {canonical_url(item["url"]): item for item in citations if item.get("url")}
        if not grounded:
            raise RuntimeError(
                "Gemini research returned no Google Search citations; refusing to save ungrounded sources"
            )

        now = datetime.now(timezone.utc).isoformat()
        for claim in data.get("claims", []):
            claim["verification_status"] = "needs_review"
            verified_sources = []
            for source in claim.get("sources", []):
                match = grounded.get(canonical_url(source.get("url", "")))
                if not match:
                    continue
                source["title"] = source.get("title") or match.get("title") or "Google Search source"
                source["publisher"] = source.get("publisher") or urlparse(match["url"]).netloc
                source["url"] = match["url"]
                source.setdefault("accessed_at", now)
                source["support_note"] = source.get("support_note") or (
                    "URL is present in Gemini Google Search grounding; reviewer must verify support for this claim."
                )
                verified_sources.append(source)
            if not verified_sources:
                raise RuntimeError(
                    f"Research claim {claim.get('claim_id', '(unknown)')} has no source URL "
                    "matching Google's grounding citations; refusing to accept fabricated references"
                )
            claim["sources"] = verified_sources
        return ResearchPacket.model_validate(data)

    def generate_script(self, research, duration: int):
        from .script import ScriptDraft
        if duration < 15 or duration > 180:
            raise ValueError("Script duration must be between 15 and 180 seconds")
        claims = [
            {"claim_id": c.claim_id, "text": c.text, "status": c.verification_status}
            for c in research.claims
        ]
        data = self._json(
            f"Buat naskah video dokumenter vertikal bahasa Indonesia berdurasi sekitar "
            f"{duration} detik untuk topik '{research.topic}'. Struktur minimal hook, body, "
            "closing. Gunakan hanya klaim dari daftar berikut; cantumkan claim_ids pada "
            "section yang menggunakannya. Jangan menambah fakta baru. Set approval_status "
            "pending. Berikan visual_direction konkret untuk tiap bagian. Klaim belum "
            "diverifikasi tidak boleh ditulis sebagai kepastian.",
            '{"title":"...","language":"id-ID","target_duration_seconds":45,'
            '"approval_status":"pending","sections":[{"section":"hook",'
            '"narration":"...","claim_ids":[],"visual_direction":"..."},'
            '{"section":"body","narration":"...","claim_ids":[],"visual_direction":"..."},'
            '{"section":"closing","narration":"...","claim_ids":[],"visual_direction":"..."}]}\n'
            f"CLAIMS: {json.dumps(claims, ensure_ascii=False)}",
        )
        data["approval_status"] = "pending"
        return ScriptDraft.model_validate(data)