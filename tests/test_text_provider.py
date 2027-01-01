import json
from unittest.mock import patch

import pytest

from engine.providers import GeminiTextProvider


def test_gemini_text_provider_generates_valid_ideas(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    payload = {"target_audience": "Indonesia", "ideas": [{
        "title": "Laut dalam", "pillar": "sains", "hook": "Apa yang ada di bawah?",
        "angle": "Eksplorasi", "researchability": "Tinggi",
        "why_it_may_interest_viewers": "Misteri alam",
    }]}
    with patch("engine.providers._request", return_value=({
        "steps": [{"type": "model_output", "content": [{"type": "text", "text": json.dumps(payload)}]}]
    }, "application/json")) as mocked:
        result = GeminiTextProvider().generate_ideas("sains", 1)
    assert result.ideas[0].title == "Laut dalam"
    request = mocked.call_args.kwargs["payload"]
    assert request["response_format"]["mime_type"] == "application/json"
    assert request["model"] == "gemini-3.8-flash"


def test_gemini_text_provider_requires_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        GeminiTextProvider().generate_ideas("sains", 1)