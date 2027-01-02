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
        audio.writeframes(b"\x01\x00" * 240)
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


def test_gemini_tts_writes_wav_and_uses_documented_speech_config(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_TTS_STYLE", "")
    response = {"candidates": [{"content": {"parts": [{
        "inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(wav_bytes()).decode()}
    }]}}]}
    with patch("engine.gemini_tts.urlopen", return_value=FakeResponse(response)) as mocked:
        output = tmp_path / "narration.wav"
        result = GeminiTTSProvider().synthesize("Halo dunia", "Kore", output)

    assert result == output
    with wave.open(str(output), "rb") as audio:
        assert audio.getnchannels() == 1
        assert audio.getsampwidth() == 2
        assert audio.getframerate() == 24000
        assert audio.getnframes() == 240
    request = mocked.call_args.args[0]
    assert request.get_header("X-goog-api-key") == "test-key"
    assert request.full_url.endswith("/models/gemini-3.8-flash-lite-tts:generateContent")
    payload = json.loads(request.data)
    assert payload["generationConfig"]["responseModalities"] == ["AUDIO"]
    speech_config = payload["generationConfig"]["speechConfig"]
    assert speech_config["voiceConfig"]["voice"] == "Kore"
    part = payload["contents"][0]["parts"][0]
    assert part["text"] == "Halo dunia"  # TTS transcript must not contain spoken instructions
    assert "speechMetadata" not in part
    assert "prebuiltVoiceConfig" not in speech_config["voiceConfig"]


def test_gemini_tts_accepts_pcm_and_wraps_it_as_wav(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    pcm = b"\x01\x00" * 240
    response = {"candidates": [{"content": {"parts": [{
        "inlineData": {"mimeType": "audio/L16; rate=24000; channels=1",
                       "data": base64.b64encode(pcm).decode()}
    }]}}]}
    with patch("engine.gemini_tts.urlopen", return_value=FakeResponse(response)):
        output = tmp_path / "narration.wav"
        GeminiTTSProvider().synthesize("Halo dunia", "Kore", output)
    with wave.open(str(output), "rb") as audio:
        assert audio.getframerate() == 24000
        assert audio.getnframes() == 240


def test_gemini_tts_requires_api_key(monkeypatch, tmp_path: Path):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        GeminiTTSProvider().synthesize("Halo", "Kore", tmp_path / "out.wav")


def test_gemini_tts_rejects_empty_text(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    with pytest.raises(ValueError, match="must not be empty"):
        GeminiTTSProvider().synthesize("  ", "Kore", tmp_path / "out.wav")


def test_gemini_tts_rejects_non_wav_response(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    response = {"output_audio": {"data": base64.b64encode(b"not a wav").decode()}}
    with patch("engine.gemini_tts.urlopen", return_value=FakeResponse(response)):
        with pytest.raises(RuntimeError, match="not WAV"):
            GeminiTTSProvider().synthesize("Halo", "Kore", tmp_path / "out.wav")


def test_gemini_tts_rejects_odd_length_pcm(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    response = {"candidates": [{"content": {"parts": [{
        "inlineData": {"mimeType": "audio/L16; rate=24000; channels=1",
                       "data": base64.b64encode(b"\x01").decode()}
    }]}}]}
    with patch("engine.gemini_tts.urlopen", return_value=FakeResponse(response)):
        with pytest.raises(RuntimeError, match="invalid byte count"):
            GeminiTTSProvider().synthesize("Halo", "Kore", tmp_path / "out.wav")



def test_gemini_tts_accepts_google_ai_studio_secret_alias(monkeypatch, tmp_path: Path):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GOOGLE_AI_STUDIO_API_KEY", "studio-key")
    response = {"candidates": [{"content": {"parts": [{
        "inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(wav_bytes()).decode()}
    }]}}]}
    with patch("engine.gemini_tts.urlopen", return_value=FakeResponse(response)) as mocked:
        GeminiTTSProvider().synthesize("Halo dunia", "Charon", tmp_path / "narration.wav")
    request = mocked.call_args.args[0]
    assert request.get_header("X-goog-api-key") == "studio-key"



def test_gemini_tts_router_uses_ordered_models_and_caps_each_at_three(tmp_path: Path):
    from engine.gemini_tts import GeminiTTSRouter

    calls = []

    class FakeProvider:
        def __init__(self, model):
            self.model = model

        def synthesize(self, text, voice, output_path):
            calls.append(self.model)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(b"ok")
            return output_path

    models = ["flash-main", "flash-lite", "flash-preview", "legacy"]
    router = GeminiTTSRouter(models=models, provider_factory=FakeProvider)
    for index in range(10):
        router.synthesize(f"chunk {index}", "Kore", tmp_path / f"{index}.wav")

    assert calls == ["flash-main"] * 3 + ["flash-lite"] * 3 + ["flash-preview"] * 3 + ["legacy"]
    assert all(count <= 3 for count in router.request_counts.values())


def test_gemini_tts_router_skips_model_after_429(tmp_path: Path):
    from engine.gemini_tts import GeminiTTSAPIError, GeminiTTSRouter

    calls = []

    class FakeProvider:
        def __init__(self, model):
            self.model = model

        def synthesize(self, text, voice, output_path):
            calls.append(self.model)
            if self.model == "flash-main":
                raise GeminiTTSAPIError(429, "quota exceeded")
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(b"ok")
            return output_path

    router = GeminiTTSRouter(
        models=["flash-main", "flash-lite", "legacy"],
        provider_factory=FakeProvider,
    )
    router.synthesize("Halo", "Kore", tmp_path / "out.wav")
    assert calls == ["flash-main", "flash-lite"]
    assert router.request_counts == {"flash-main": 1, "flash-lite": 1, "legacy": 0}
    assert router.disabled_models == {"flash-main"}


def test_gemini_tts_router_fails_when_all_model_budgets_are_exhausted(tmp_path: Path):
    from engine.gemini_tts import GeminiTTSRouter

    calls = []

    class FakeProvider:
        def __init__(self, model):
            self.model = model

        def synthesize(self, text, voice, output_path):
            calls.append(self.model)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(b"ok")
            return output_path

    router = GeminiTTSRouter(
        models=["first", "second"],
        max_requests_per_model=1,
        provider_factory=FakeProvider,
    )
    router.synthesize("one", "Kore", tmp_path / "one.wav")
    router.synthesize("two", "Kore", tmp_path / "two.wav")
    with pytest.raises(RuntimeError, match="exhausted"):
        router.synthesize("three", "Kore", tmp_path / "three.wav")
    assert calls == ["first", "second"]


def test_gemini_tts_router_defaults_to_current_supported_models():
    from engine.gemini_tts import GeminiTTSRouter

    router = GeminiTTSRouter()
    assert router.models == [
        "gemini-3.8-flash-lite-tts",
        "gemini-3.8-flash-tts",
    ]
