import base64
import io
import json
import wave
from pathlib import Path
from unittest.mock import patch

import pytest

from engine.gemini_tts import GeminiTTSProvider


def wav_bytes() -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(24000)
        audio.writeframes(b"\x00\x00" * 240)
    return buffer.getvalue()


class FakeResponse:
    def __init__(self, payload: dict):
        self.payload = json.dumps(payload).encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


def test_gemini_tts_writes_wav_and_uses_api_key(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    pcm = b"\x00\x00" * 240
    response = {
        "candidates": [{
            "content": {
                "parts": [{
                    "inlineData": {
                        "mimeType": "audio/L16;rate=24000",
                        "data": base64.b64encode(pcm).decode(),
                    }
                }]
            }
        }]
    }
    with patch("engine.gemini_tts.urlopen", return_value=FakeResponse(response)) as mocked:
        output = tmp_path / "narration.wav"
        result = GeminiTTSProvider().synthesize("Halo dunia", "Kore", output)

    assert result == output
    with wave.open(str(output), "rb") as audio:
        assert audio.getnchannels() == 1
        assert audio.getsampwidth() == 2
        assert audio.getframerate() == 24000
        assert audio.readframes(240) == pcm
    request = mocked.call_args.args[0]
    assert request.get_header("X-goog-api-key") == "test-key"
    assert request.full_url.endswith("/models/gemini-3.8-flash-tts:generateContent")
    payload = json.loads(request.data)
    assert payload["generationConfig"]["responseModalities"] == ["AUDIO"]
    assert payload["generationConfig"]["speechConfig"]["voiceConfig"]["prebuiltVoiceConfig"]["voiceName"] == "Kore"
    assert "Halo dunia" in payload["contents"][0]["parts"][0]["text"]


def test_gemini_tts_accepts_legacy_wav_response(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    audio = wav_bytes()
    response = {"output_audio": {"data": base64.b64encode(audio).decode()}}
    with patch("engine.gemini_tts.urlopen", return_value=FakeResponse(response)):
        output = tmp_path / "narration.wav"
        GeminiTTSProvider().synthesize("Halo dunia", "Kore", output)
    assert output.read_bytes() == audio


def test_gemini_tts_requires_api_key(monkeypatch, tmp_path: Path):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        GeminiTTSProvider().synthesize("Halo", "Kore", tmp_path / "out.wav")


def test_gemini_tts_rejects_non_wav_response(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    response = {"output_audio": {"data": base64.b64encode(b"not a wav").decode()}}
    with patch("engine.gemini_tts.urlopen", return_value=FakeResponse(response)):
        with pytest.raises(RuntimeError, match="not WAV"):
            GeminiTTSProvider().synthesize("Halo", "Kore", tmp_path / "out.wav")
