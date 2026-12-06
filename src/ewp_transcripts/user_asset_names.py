"""Readable portable names for explicit user assets, without path interpretation."""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path


def readable_stem(name: str, *, fallback: str) -> str:
    original = unicodedata.normalize("NFC", name).strip()
    visible = "".join("-" if unicodedata.category(c) in {"Cc", "Cf", "Cs"} else c for c in original)
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f\x7f]', "-", visible).rstrip(" .")
    if not stem or stem in {".", ".."}:
        stem = fallback
    if re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", stem, re.I):
        stem = "_" + stem
    while len(stem.encode("utf-8")) > 160:
        stem = stem[:-1]
    if stem != original:
        stem += "--" + hashlib.sha256(original.encode("utf-8", "surrogatepass")).hexdigest()[:12]
    return stem


def profile_filename(name: str) -> str:
    if name in {"My profile", "Mój profil", "user-profile"}:
        return "user-profile.json"
    return readable_stem(name, fallback="user-profile") + ".json"


def dictionary_destination(root: Path, payload: str, *, preserve_conflict: bool = False) -> Path:
    """Caller validates the edition before deriving its project/language directories."""
    document = json.loads(payload)
    project = readable_stem(document["project_id"], fallback="project")
    kind = (
        "translation-" + document["source_language"] + "-" + document["target_language"]
        if "source_language" in document
        else "correction-" + document["language"]
    )
    parent = root / project / readable_stem(kind, fallback="dictionary")
    stem = readable_stem(document["dictionary_id"], fallback="dictionary")
    destination = parent / (stem + ".json")
    if any(p.is_symlink() or p.is_junction() for p in (destination, *destination.parents)):
        raise ValueError("Dictionary destination must not be linked")
    if destination.exists() and (
        not destination.is_file() or destination.stat().st_size > 16 * 1024 * 1024
    ):
        raise ValueError("Dictionary destination is not a bounded regular file")
    if (
        preserve_conflict
        and destination.exists()
        and destination.read_bytes() != payload.encode("utf-8")
    ):
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
        destination = parent / f"{stem}--{digest}.json"
    return destination
