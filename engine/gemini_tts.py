"""Google AI Studio Gemini TTS adapter using the public Gemini API."""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class GeminiTTSProvider:
    """Generate WAV narration with Gemini TTS via the AI Studio API key.

    The Interactions API currently requires v1beta for Gemini audio output.
    """

    def __init__(self) -> None:
        self.api_key = os.getenv("GEMINI_API_KEY", "")
        self.model = os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
        self.style = os.getenv(
            "GEMINI_TTS_STYLE",
            "Natural Indonesian documentary narration. Clear diction, warm and confident, "
            "moderate pace, subtle dramatic emphasis, no exaggerated acting.",
        )
        self.endpoint = os.getenv(
            "GEMINI_API_ENDPOINT",
            "https://generativelanguage.googleapis.com/v1beta/interactions",
        )

    def synthesize(self, text: str, voice: str, output_path: Path) -> Path:
        if not self.api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not configured. Add it to the environment or "
                "GitHub Actions Secrets; never commit the key."
            )
        if not text.strip():
            raise ValueError("TTS input text must not be empty")

        payload = {
            "model": self.model,
            "input": [{
                "type": "user_input",
                "content": [{
                    "type": "text",
                    "text": text,
                    "annotations": [{
                        "type": "speech_metadata",
                        "style": self.style,
                    }],
                }],
            }],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice or "Kore"}]},
        }
        request = Request(
            self.endpoint,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "x-goog-api-key": self.api_key,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=240) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1200]
            raise RuntimeError(
                f"Gemini TTS API returned HTTP {exc.code}: {detail}"
            ) from exc
        except (URLError, TimeoutError) as exc:
            raise RuntimeError(f"Gemini TTS request failed: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise RuntimeError("Gemini TTS returned invalid JSON") from exc

        audio = (result.get("output_audio") or {}).get("data")
        if not audio:
            raise RuntimeError(
                "Gemini TTS response did not contain output_audio.data; "
                f"response keys: {', '.join(sorted(result.keys()))}"
            )
        try:
            audio_bytes = base64.b64decode(audio, validate=True)
        except (ValueError, TypeError) as exc:
            raise RuntimeError("Gemini TTS returned invalid base64 audio") from exc
        if not audio_bytes:
            raise RuntimeError("Gemini TTS returned an empty audio payload")
        if not audio_bytes.startswith(b"RIFF") or audio_bytes[8:12] != b"WAVE":
            raise RuntimeError(
                "Gemini TTS response was not WAV audio. Check response_format/API version."
            )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(audio_bytes)
        return output_path
