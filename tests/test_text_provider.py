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


def test_gemini_research_uses_google_search_and_keeps_only_grounded_urls(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    grounded_url = "https://www.nasa.gov/example"
    payload = {
        "topic": "Eksplorasi Mars",
        "claims": [{
            "claim_id": "claim-001",
            "text": "Mars memiliki atmosfer yang sangat tipis.",
            "verification_status": "verified",
            "reviewer_note": "",
            "sources": [
                {"title": "NASA Mars Facts", "publisher": "NASA", "url": grounded_url,
                 "accessed_at": "2027-01-01T00:00:00Z", "support_note": "NASA menjelaskan atmosfer Mars."},
                {"title": "Fabricated source", "publisher": "Unknown", "url": "https://fake.invalid/source",
                 "accessed_at": "2027-01-01T00:00:00Z", "support_note": "This should be removed."},
            ],
        }],
    }
    response = {"steps": [{"type": "model_output", "content": [{
        "type": "text", "text": json.dumps(payload),
        "annotations": [{"type": "url_citation", "title": "NASA Mars Facts", "url": grounded_url}],
    }]}]}
    with patch("engine.providers._request", return_value=(response, "application/json")) as mocked:
        result = GeminiTextProvider().research("Eksplorasi Mars")

    request = mocked.call_args.kwargs["payload"]
    assert request["store"] is False
    assert request["tools"] == [{"type": "google_search"}]
    assert len(result.claims[0].sources) == 1
    assert str(result.claims[0].sources[0].url) == grounded_url
    assert result.claims[0].verification_status == "needs_review"


def test_gemini_research_rejects_sources_without_grounding(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    payload = {
        "topic": "Topik",
        "claims": [{
            "claim_id": "claim-001", "text": "Klaim faktual yang cukup panjang.",
            "sources": [{"title": "Fake", "publisher": "Fake", "url": "https://fake.invalid",
                         "accessed_at": "2027-01-01T00:00:00Z", "support_note": "No search citation."}],
        }],
    }
    response = {"steps": [{"type": "model_output", "content": [{"type": "text", "text": json.dumps(payload)}]}]}
    with patch("engine.providers._request", return_value=(response, "application/json")):
        with pytest.raises(RuntimeError, match="no Google Search citations"):
            GeminiTextProvider().research("Topik")