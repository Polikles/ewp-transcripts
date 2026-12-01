"""Export allowlisted F11 metadata; never copy raw NetLog parameters into the report.

Raw NetLog is private even in Default mode. This helper needs only Python's standard library.
It does not resolve domains, read credentials, inspect content, or make network requests.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES = 32 * 1024 * 1024
METHODS = {"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "CONNECT"}
MIMES = {
    "application/json",
    "application/octet-stream",
    "application/x-protobuf",
    "application/protobuf",
    "application/grpc",
    "text/plain",
    "text/html",
    "application/javascript",
    "text/javascript",
    "text/css",
    "image/png",
    "image/svg+xml",
}
EVENTS = {
    "URL_REQUEST_START_JOB",
    "REQUEST_ALIVE",
    "URL_REQUEST_REDIRECTED",
    "HTTP_TRANSACTION_SEND_REQUEST_HEADERS",
    "HTTP_TRANSACTION_READ_RESPONSE_HEADERS",
    "HTTP2_SESSION_SEND_HEADERS",
    "HTTP2_SESSION_RECV_HEADERS",
    "HOST_RESOLVER_MANAGER_REQUEST",
    "HOST_RESOLVER_MANAGER_JOB",
    "HOST_RESOLVER_IMPL_REQUEST",
    "TCP_CONNECT",
    "TCP_CONNECT_ATTEMPT",
    "SSL_CONNECT",
    "SOCKET_BYTES_SENT",
    "SOCKET_BYTES_RECEIVED",
}


def public_origin(value: object, *, bare: bool = False) -> str | None:
    """Keep scheme/host/port only. URLs, paths, queries and userinfo are never returned."""
    if not isinstance(value, str) or len(value) > 32768 or any(ord(c) < 32 for c in value):
        return None
    try:
        url = urlsplit("https://" + value if bare and "://" not in value else value)
        if url.scheme not in {"http", "https"} or not url.hostname:
            return None
        host = url.hostname.encode("idna").decode("ascii").lower().rstrip(".")
        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            if (
                len(host) > 253
                or "." not in host
                or host.endswith((".localhost", ".local", ".internal", ".lan", ".home", ".arpa"))
                or not all(
                    re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", p)
                    for p in host.split(".")
                )
            ):
                return None
        else:
            if not address.is_global or address.is_multicast:
                return None
            host = f"[{host}]" if address.version == 6 else host
        port = url.port
        return f"{url.scheme}://{host}" + (f":{port}" if port is not None else "")
    except (ValueError, UnicodeError):
        return None


def public_addresses(value: object) -> set[str]:
    values = value if isinstance(value, list) else [value]
    result = set()
    for item in values[:64]:
        if not isinstance(item, str):
            continue
        try:
            try:
                address = ipaddress.ip_address(item)
            except ValueError:
                address = ipaddress.ip_address(urlsplit("tcp://" + item).hostname or "")
            if address.is_global and not address.is_multicast:
                result.add(str(address))
        except ValueError:
            continue
    return result


def summarize(document: dict) -> dict:
    if not isinstance(document, dict):
        raise ValueError("Invalid NetLog root")
    events = document.get("events")
    constants = document.get("constants")
    if not isinstance(events, list) or not events or not isinstance(constants, dict):
        raise ValueError("Missing NetLog events/constants")
    names = constants.get("logEventTypes", {})
    if not isinstance(names, dict):
        raise ValueError("Invalid event map")
    event_names = {
        number: name for name, number in names.items() if name in EVENTS and type(number) is int
    }
    groups: dict[int, dict[str, set]] = {}
    dns, addresses, counts = set(), set(), Counter()
    for event in events:
        if not isinstance(event, dict):
            continue
        name = event_names.get(event.get("type"), "OTHER")
        counts[name] += 1
        params = event.get("params", {})
        source = event.get("source", {})
        if not isinstance(params, dict) or not isinstance(source, dict):
            continue
        if name.startswith("HOST_RESOLVER_"):
            host = public_origin(params.get("host"), bare=True)
            if host:
                dns.add(host)
        if name in {"TCP_CONNECT", "TCP_CONNECT_ATTEMPT", "HOST_RESOLVER_MANAGER_JOB"}:
            for key in (
                "address",
                "address_list",
                "addresses",
                "remote_address",
                "remote_endpoint",
            ):
                addresses.update(public_addresses(params.get(key)))
        identifier = source.get("id")
        if (
            type(identifier) is not int
            or identifier < 0
            or len(groups) >= 5000
            and identifier not in groups
        ):
            continue
        group = groups.setdefault(
            identifier,
            {
                k: set()
                for k in (
                    "origins",
                    "methods",
                    "status_codes",
                    "content_types",
                    "declared_lengths",
                )
            },
        )
        if name in {"URL_REQUEST_START_JOB", "REQUEST_ALIVE", "URL_REQUEST_REDIRECTED"}:
            origin = public_origin(params.get("url"))
            if origin:
                group["origins"].add(origin)
                method = params.get("method")
                if method in METHODS:
                    group["methods"].add(method)
        if name in {"HTTP_TRANSACTION_READ_RESPONSE_HEADERS", "HTTP2_SESSION_RECV_HEADERS"}:
            headers = params.get("headers", [])
            if isinstance(headers, str):
                headers = headers.splitlines()
            if not isinstance(headers, list):
                continue
            for header in headers[:256]:
                if not isinstance(header, str):
                    continue
                status = re.match(r"^(?:HTTP/\S+|:status:)\s+(\d{3})(?:\s|$)", header)
                if status:
                    group["status_codes"].add(int(status[1]))
                key, _, value = header.partition(":")
                value = value.strip()
                if key.lower() == "content-type":
                    mime = value.split(";", 1)[0].strip().lower()
                    group["content_types"].add(mime if mime in MIMES else "other")
                if key.lower() == "content-length" and re.fullmatch(r"\d{1,15}", value):
                    group["declared_lengths"].add(int(value))
    requests = [
        {key: sorted(values) for key, values in group.items()}
        for group in groups.values()
        if group["origins"]
    ]
    return {
        "schema": "ewp-f11-netlog-summary-v1",
        "result": "SUMMARY_READY",
        "event_count": len(events),
        "recognized_event_counts": dict(sorted(counts.items())),
        "source_groups": requests[:500],
        "dns_origins": sorted(dns)[:500],
        "public_addresses": sorted(addresses)[:500],
        "limits_reached": len(groups) >= 5000
        or len(requests) > 500
        or len(dns) > 500
        or len(addresses) > 500,
        "exported": (
            "Non-local-looking origins/public IPs, known methods/status/MIME/declared lengths "
            "and event counts only"
        ),
        "limitations": [
            (
                "No URL paths, queries, fragments, userinfo, arbitrary headers, body bytes "
                "or client command lines exported."
            ),
            (
                "Hostnames/IPs are identifying metadata, not anonymous data "
                "or a proven service purpose."
            ),
            (
                "DNS is not resolved here; a non-local-looking hostname might still resolve "
                "to a private address."
            ),
            (
                "Groups use NetLog source IDs; redirects/retries can share a group. "
                "Separate sources are not joined."
            ),
            (
                "Content-Length is a declared response length, "
                "not measured uploaded audio or wire bytes."
            ),
            (
                "Runtime/native requests outside NetLog can be absent; "
                "no observations is not proof of no egress."
            ),
            (
                "Default raw NetLog can contain sensitive URLs/custom headers/identifiers; "
                "keep it private locally."
            ),
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.input.is_symlink() or not 0 < args.input.stat().st_size <= MAX_BYTES:
            raise ValueError("Missing, linked or oversized NetLog")
        with args.input.open("rb") as source:
            data = source.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("Oversized NetLog")
        report = summarize(json.loads(data.decode("utf-8-sig")))
        with args.output.open("x", encoding="utf-8") as target:
            target.write(json.dumps(report, indent=2) + "\n")
        print("Allowlisted summary ready; raw NetLog remains private on this computer.")
        return 0
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        print(
            "Cannot summarize NetLog safely (missing, incomplete, unsupported, or invalid output). "
            "No raw data exported."
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
