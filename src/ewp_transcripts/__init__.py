"""Public package interface for EWP-transcripts."""

from ewp_transcripts._version import __version__
from ewp_transcripts.telemetry import enforce_telemetry_policy

# This runs before CLI/application imports, including fresh worker interpreters.
enforce_telemetry_policy()

__all__ = ["__version__"]
