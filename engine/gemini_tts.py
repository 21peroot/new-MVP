"""Gemini TTS adapter using the Gemini generateContent speech configuration."""
from __future__ import annotations

import base64
import json
import os
import wave
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class GeminiTTSAPIError(RuntimeError):
    """HTTP error returned by the Gemini TTS API."""

    def __init__(self, status_code: int, message: str, retry_after: str | None = None):
        self.status_code = status_code
        self.retry_after = retry_after
        super().__init__(message)


class GeminiTTSProvider:
    """Generate a validated WAV narration with a configurable Gemini TTS model."""

    def __init__(self, model: str | None = None) -> None:
        self.api_key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_AI_STUDIO_API_KEY")
                        or os.getenv("GOOGLE_AI_STUDIO", ""))
        self.model = model or os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-lite-tts")
        default_style = "Natural Indonesian documentary narration; clear diction; warm, confident, moderate pace."
        self.style = os.getenv("GEMINI_TTS_STYLE", "").strip() or default_style
        self.endpoint = os.getenv(
            "GEMINI_API_ENDPOINT", "https://generativelanguage.googleapis.com/v1beta"
        ).rstrip("/")

    def synthesize(self, text: str, voice: str, output_path: Path) -> Path:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured; narration is mandatory for final render")
        transcript = text.strip()
        if not transcript:
            raise ValueError("TTS input text must not be empty")

        # Keep the transcript verbatim. The configured Flash TTS models do not
        # consistently support speechMetadata; sending it causes HTTP 400 and
        # prevents the router from trying the next model. Voice selection is
        # supported through speechConfig for the configured model pool.
        part = {"text": transcript}
        payload = {
            "contents": [{"role": "user", "parts": [part]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {"voice": voice or "Charon"},
                },
            },
        }
        request = Request(
            f"{self.endpoint}/models/{self.model}:generateContent",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"x-goog-api-key": self.api_key, "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=300) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            try:
                detail = exc.read().decode("utf-8", errors="replace")[:500]
            except Exception:
                detail = ""
            detail = " ".join(detail.split())
            suffix = f": {detail}" if detail else ""
            raise GeminiTTSAPIError(
                exc.code, f"Gemini TTS API returned HTTP {exc.code}{suffix}",
                exc.headers.get("Retry-After") if exc.headers else None,
            ) from None
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Gemini TTS request failed: {type(exc).__name__}") from None

        if not isinstance(result, dict):
            raise RuntimeError("Gemini TTS API returned an unexpected response")
        encoded = (result.get("output_audio") or {}).get("data")
        audio_mime = (result.get("output_audio") or {}).get("mime_type", "audio/wav")
        if not encoded:
            for step in result.get("steps", []):
                if step.get("type") != "model_output":
                    continue
                for block in step.get("content", []):
                    if block.get("type") == "audio" and block.get("data"):
                        encoded = block["data"]
                        audio_mime = block.get("mime_type", block.get("mimeType", "audio/wav"))
                        break
                if encoded:
                    break
        if not encoded:
            candidates = result.get("candidates") or []
            for part in ((candidates[0].get("content") or {}).get("parts") or []) if candidates else []:
                inline = part.get("inlineData") or part.get("inline_data") or {}
                if inline.get("data"):
                    encoded = inline["data"]
                    audio_mime = inline.get("mimeType", inline.get("mime_type", "audio/wav"))
                    break
        if not encoded:
            reason = ((result.get("candidates") or [{}])[0]).get("finishReason", "no audio block")
            raise RuntimeError(f"Gemini TTS returned no audio ({reason})")

        try:
            audio_bytes = base64.b64decode(encoded, validate=True)
        except (ValueError, TypeError) as exc:
            raise RuntimeError("Gemini TTS returned invalid base64 audio") from exc
        if not audio_bytes:
            raise RuntimeError("Gemini TTS returned empty audio")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        if audio_bytes.startswith(b"RIFF") and audio_bytes[8:12] == b"WAVE":
            output_path.write_bytes(audio_bytes)
        elif "l16" in audio_mime.lower() or "pcm" in audio_mime.lower():
            if len(audio_bytes) % 2:
                raise RuntimeError("Gemini TTS returned PCM with an invalid byte count")
            try:
                with wave.open(str(output_path), "wb") as wav:
                    wav.setnchannels(1)
                    wav.setsampwidth(2)
                    wav.setframerate(24000)
                    wav.writeframes(audio_bytes)
            except (wave.Error, EOFError) as exc:
                output_path.unlink(missing_ok=True)
                raise RuntimeError("Gemini TTS returned invalid PCM audio") from exc
        else:
            raise RuntimeError("Gemini TTS response is not WAV (missing RIFF header)")

        try:
            with wave.open(str(output_path), "rb") as wav:
                if wav.getnchannels() != 1 or wav.getsampwidth() != 2 or wav.getframerate() != 24000 or wav.getnframes() <= 0:
                    raise RuntimeError("Gemini TTS returned an unsupported or empty WAV format")
                frames = wav.readframes(wav.getnframes())
                if not any(frames):
                    raise RuntimeError("Gemini TTS returned silent audio")
        except (wave.Error, EOFError) as exc:
            output_path.unlink(missing_ok=True)
            raise RuntimeError("Gemini TTS output is not a valid WAV file") from exc
        return output_path


class GeminiTTSRouter:
    """Route narration through ordered models with a strict per-model request budget."""

    # Use only the current Gemini 3.8 speech models. The 3.1 preview is
    # legacy/retired, and Gemini 2.5 preview TTS models have shut down.
    # Full Flash remains the fallback when Lite is rate-limited.
    DEFAULT_MODELS = (
        "gemini-3.8-flash-lite-tts",
        "gemini-3.8-flash-tts",
    )
    FALLBACK_HTTP_STATUSES = {403, 404, 429, 500, 502, 503, 504}

    def __init__(self, max_requests_per_model: int = 3, models: list[str] | None = None,
                 provider_factory=GeminiTTSProvider) -> None:
        if max_requests_per_model < 1:
            raise ValueError("max_requests_per_model must be at least 1")
        configured = models
        if configured is None:
            env_models = os.getenv("GEMINI_TTS_MODELS", "").strip()
            if env_models:
                configured = [name.strip() for name in env_models.split(",") if name.strip()]
            else:
                preferred = os.getenv("GEMINI_TTS_MODEL", self.DEFAULT_MODELS[0]).strip()
                configured = [preferred, *self.DEFAULT_MODELS]
        self.models = list(dict.fromkeys(configured))
        if not self.models:
            raise ValueError("At least one Gemini TTS model must be configured")
        self.max_requests_per_model = max_requests_per_model
        self.request_counts = {model: 0 for model in self.models}
        self.disabled_models: set[str] = set()
        self.provider_factory = provider_factory

    def synthesize(self, text: str, voice: str, output_path: Path) -> Path:
        last_error: GeminiTTSAPIError | None = None
        for model in self.models:
            if model in self.disabled_models or self.request_counts[model] >= self.max_requests_per_model:
                continue
            # Count every attempted API request, including requests rejected by quota.
            self.request_counts[model] += 1
            try:
                return self.provider_factory(model=model).synthesize(text, voice, output_path)
            except GeminiTTSAPIError as exc:
                if exc.status_code not in self.FALLBACK_HTTP_STATUSES:
                    raise
                last_error = exc
                if exc.status_code == 429:
                    # A quota/rate-limit response means this model is unavailable for
                    # the remainder of this render; do not spend more requests on it.
                    self.disabled_models.add(model)
                continue
        counts = ", ".join(f"{name}={count}/{self.max_requests_per_model}"
                           for name, count in self.request_counts.items())
        detail = f" Last API error: {last_error}" if last_error else ""
        raise RuntimeError(f"All configured Gemini TTS models are exhausted ({counts}).{detail}") from last_error
