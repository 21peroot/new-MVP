"""Google AI Studio Gemini text-to-speech adapter (Gemini generateContent API)."""
from __future__ import annotations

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
        prompt = f"{self.style}\n\nSpeak in Indonesian. Read the following text naturally and faithfully:\n\n{text}"
        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice or "Kore"}}},
            },
        }
        url = f"{self.endpoint}/models/{self.model}:generateContent"
        request = Request(url, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"x-goog-api-key": self.api_key, "Content-Type": "application/json"},
            method="POST")
        try:
            with urlopen(request, timeout=300) as response:
                result = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            # HTTP exception bodies may contain account details; never print auth material.
            code = getattr(exc, "code", None)
            if code:
                raise RuntimeError(f"Gemini TTS API returned HTTP {code}") from None
            raise RuntimeError(f"Gemini TTS request failed: {type(exc).__name__}") from None

        candidates = result.get("candidates") or []
        parts = (candidates[0].get("content") or {}).get("parts") or [] if candidates else []
        audio = next((part.get("inlineData", {}).get("data") for part in parts
                      if part.get("inlineData", {}).get("data")), None)
        if not audio:
            reason = candidates[0].get("finishReason", "unknown") if candidates else "no candidate"
            raise RuntimeError(f"Gemini TTS returned no audio (finish reason: {reason})")
        import base64
        pcm = base64.b64decode(audio, validate=True)
        # Gemini TTS returns 24 kHz, 16-bit mono PCM (L16).
        if not pcm:
            raise RuntimeError("Gemini TTS returned empty audio")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(output_path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(24000)
            wav.writeframes(pcm)
        return output_path
