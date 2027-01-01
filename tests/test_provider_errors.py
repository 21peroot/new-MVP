from urllib.error import HTTPError
from unittest.mock import patch
import pytest
from engine.providers import _request


def test_provider_http_error_does_not_leak_response_body():
    error = HTTPError("https://provider.invalid", 400, "bad request", None, None)
    error.read = lambda size=-1: b"echoed-secret-or-private-prompt"
    with patch("engine.providers.urlopen", side_effect=error):
        with pytest.raises(RuntimeError, match="HTTP 400") as caught:
            _request("https://provider.invalid")
    assert "echoed-secret-or-private-prompt" not in str(caught.value)

def test_provider_http_error_exposes_bounded_structured_diagnostic():
    body = b'{"errors":[{"code":10000,"message":"Invalid account permission"}]}'
    error = HTTPError("https://provider.invalid", 403, "forbidden", None, None)
    error.read = lambda size=-1: body
    with patch("engine.providers.urlopen", side_effect=error):
        with pytest.raises(RuntimeError, match="HTTP 403") as caught:
            _request("https://provider.invalid")
    assert "10000" in str(caught.value)
    assert "Invalid account permission" in str(caught.value)
