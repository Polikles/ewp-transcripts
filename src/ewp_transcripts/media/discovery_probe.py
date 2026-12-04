"""Request-local successful probe reuse, invalidated when source identity changes."""

from collections.abc import Callable
from pathlib import Path

from ewp_transcripts.domain import MediaProbeResult


class DiscoveryProbeCache:
    def __init__(self, probe: Callable[[Path], MediaProbeResult]) -> None:
        self._probe = probe
        self._values: dict[Path, tuple[tuple[int, ...], MediaProbeResult]] = {}

    @staticmethod
    def _identity(path: Path) -> tuple[int, ...]:
        value = path.stat()
        return value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns, value.st_ctime_ns

    def probe(self, path: Path) -> MediaProbeResult:
        key = path.absolute()
        before = self._identity(key)
        cached = self._values.get(key)
        if cached is not None and cached[0] == before:
            return cached[1]
        result = self._probe(key)
        if self._identity(key) == before:
            self._values[key] = before, result
        else:
            self._values.pop(key, None)
        return result
