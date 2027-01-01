"""Google AI Studio Gemini text-to-speech adapter (Gemini generateContent API)."""
from __future__ import annotations

import base64
import json
import os
import wave
from pathlib import Path
from urllib.request import Request, urlopen


class GeminiTTSProvider:
    """Generate Indonesian narration as a WAV file using Gemini native audio output."""

    def __init__(self) -> None:
        self.api_key = os.getenv("GEMINI_API_KEY", "")
        self.model = os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
        self.style = os.getenv(
            "GEMINI_TTS_STYLE",
            "Natural Indonesian documentary narration; clear diction; warm and confident; moderate pace.",
        )
        self.endpoint = os.getenv(
            "GEMINI_API_ENDPOINT",
            "https://generativelanguage.googleapis.com/v1beta",
        ).rstrip("/")

    def synthesize(self, text: str, voice: str, output_path: Path) -> Path:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        if not text.strip():
            raise ValueError("TTS input text must not be empty")

        prompt = (
            f"{self.style}\n\nSpeak in Indonesian. "
            f"Read the following text naturally and faithfully:\n\n{text}"
        )
        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {
                        "prebuiltVoiceConfig": {"voiceName": voice or "Kore"}
                    }
                },
            },
        }
        url = f"{self.endpoint}/models/{self.model}:generateContent"
        request = Request(
            url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "x-goog-api-key": self.api_key,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=300) as response:
                result = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            code = getattr(exc, "code", None)
            if code:
                raise RuntimeError(f"Gemini TTS API returned HTTP {code}") from None
            raise RuntimeError(
                f"Gemini TTS request failed: {type(exc).__name__}"
            ) from None

        # Accept the native generateContent inlineData PCM response. The
        # output_audio branch is retained for older adapters and test fixtures
        # that return an already-wrapped WAV file.
        legacy_audio = (result.get("output_audio") or {}).get("data")
        candidates = result.get("candidates") or []
        parts = (
            (candidates[0].get("content") or {}).get("parts") or []
            if candidates
            else []
        )
        inline_audio = next(
            (
                part.get("inlineData", {}).get("data")
                for part in parts
                if part.get("inlineData", {}).get("data")
            ),
            None,
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        if legacy_audio:
            audio_bytes = base64.b64decode(legacy_audio, validate=True)
            if not audio_bytes.startswith(b"RIFF") or audio_bytes[8:12] != b"WAVE":
                raise RuntimeError("Gemini TTS response is not WAV audio")
            try:
                output_path.write_bytes(audio_bytes)
                with wave.open(str(output_path), "rb") as wav:
                    if wav.getnchannels() < 1 or wav.getframerate() < 1:
                        raise RuntimeError("Gemini TTS returned invalid WAV metadata")
            except (wave.Error, EOFError) as exc:
                output_path.unlink(missing_ok=True)
                raise RuntimeError("Gemini TTS response is not WAV audio") from exc
            return output_path

        if not inline_audio:
            reason = (
                candidates[0].get("finishReason", "unknown")
                if candidates
                else "no candidate"
            )
            raise RuntimeError(
                f"Gemini TTS returned no audio (finish reason: {reason})"
            )

        pcm = base64.b64decode(inline_audio, validate=True)
        if not pcm:
            raise RuntimeError("Gemini TTS returned empty audio")
        # Gemini native speech output is 24 kHz, 16-bit mono PCM.
        try:
            with wave.open(str(output_path), "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(24000)
                wav.writeframes(pcm)
        except (wave.Error, EOFError) as exc:
            output_path.unlink(missing_ok=True)
            raise RuntimeError("Gemini TTS returned invalid PCM audio") from exc
        return output_path
