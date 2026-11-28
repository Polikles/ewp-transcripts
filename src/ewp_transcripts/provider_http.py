"""Bounded provider HTTP with an explicit redirect boundary for cloud and local APIs."""

from __future__ import annotations

import urllib.error
import urllib.request
from contextlib import suppress
from ipaddress import ip_address
from typing import Any
from urllib.parse import urlsplit

MAX_PROVIDER_RESPONSE = 16 * 1024 * 1024


class RejectProviderRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(
        self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str
    ) -> None:
        # Never follow even same-host redirects: endpoint consent binds the original URL.
        raise urllib.error.HTTPError(req.full_url, code, "Provider redirect refused", headers, None)


def open_provider(request: urllib.request.Request, *, timeout: float) -> Any:
    parsed = urlsplit(request.full_url)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.fragment
    ):
        raise OSError("Invalid provider endpoint")
    loopback = parsed.hostname.casefold() == "localhost"
    with suppress(ValueError):
        loopback = loopback or ip_address(parsed.hostname).is_loopback
    handlers: list[Any] = [RejectProviderRedirect()]
    if loopback:
        # Local transcript requests must not be routed through inherited HTTP proxies.
        handlers.append(urllib.request.ProxyHandler({}))
    return urllib.request.build_opener(*handlers).open(request, timeout=timeout)


def read_provider_response(response: Any, *, limit: int = MAX_PROVIDER_RESPONSE) -> bytes:
    """Bound the bytes actually read, including responses without Content-Length."""
    raw: bytes = response.read(limit + 1)
    if len(raw) > limit:
        raise OSError("Provider response exceeds the safe size limit")
    return raw
