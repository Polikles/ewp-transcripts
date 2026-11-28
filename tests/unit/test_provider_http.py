"""Exercise redirect refusal and actual read bounds without a provider or real key."""

import io
import urllib.error
import urllib.request
from email.message import Message

import pytest

from ewp_transcripts.provider_http import (
    RejectProviderRedirect,
    open_provider,
    read_provider_response,
)


@pytest.mark.parametrize("code", [301, 302, 303, 307, 308])
@pytest.mark.parametrize(
    "target",
    ["https://other.invalid/path", "http://provider.invalid/path", "http://127.0.0.1/path"],
)
def test_redirect_never_creates_a_second_request(code, target):
    request = urllib.request.Request(
        "https://provider.invalid/api/v1/key", headers={"Authorization": "Bearer synthetic"}
    )
    with pytest.raises(urllib.error.HTTPError) as error:
        RejectProviderRedirect().redirect_request(request, None, code, "Found", Message(), target)
    assert error.value.code == code
    assert "synthetic" not in str(error.value)


def test_bounds_apply_without_content_length_and_accept_exact_limit():
    assert read_provider_response(io.BytesIO(b"1234"), limit=4) == b"1234"
    with pytest.raises(OSError, match="size limit"):
        read_provider_response(io.BytesIO(b"12345"), limit=4)


def test_loopback_ignores_proxy_environment_and_rejects_credentialed_urls(monkeypatch):
    from unittest.mock import Mock

    builder = Mock()
    monkeypatch.setattr(urllib.request, "build_opener", builder)
    open_provider(urllib.request.Request("http://127.0.0.1:1234/v1/models"), timeout=2)
    proxy = next(h for h in builder.call_args.args if isinstance(h, urllib.request.ProxyHandler))
    assert proxy.proxies == {}
    builder.reset_mock()
    with pytest.raises(OSError):
        open_provider(urllib.request.Request("https://:secret@host.invalid/v1"), timeout=2)
    builder.assert_not_called()
