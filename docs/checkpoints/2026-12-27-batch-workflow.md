# 0.30.0 batch workflow implementation — 2026-12-27

The working tree includes source batch actions above the queues in Transcribe, Optional correction
and Source review and export. The ASR export action asks for confirmation before offering formats.
LLM-corrected draft export uses a separate output directory. Both report written and skipped files
and errors per recording or format. The queue retains up to 300 recordings and supports pause at
the recording boundary and explicit resume. Paused workspace snapshots use version 5. The
correction worker records the exact selected results and outcomes locally and keeps provider keys
and permission to send requests in the active session.

The external TXT option sits in a collapsed fallback control in Source review and export. It
explains its limits before the file picker. Matching uses the chosen review and unique ordered
text anchors. The comparison leaves ambiguous edits for the user to place in the existing speaker
blocks. The server validates the base hash and block identities. The user saves a draft and
continues through the existing preview and verification flow. The ASR result is the immutable
revision base. The bilingual user guides and offline mirrors describe both design trade-offs.

Ruff, formatting and mypy passed. Pytest reported 1,646 passed, 52 skipped and two known
multiprocessing warnings. Targeted coverage includes 77 synthetic queue entries, atomic pause
at the recording boundary, correction recovery and interruption handling, selected export and
repeat behaviour, and text-only draft updates. Chromium 159 ran the actual loopback application
with synthetic result files and controlled ASR and LLM responses. The run covered raw and
corrected batch export, comparison editing and saving, desktop and narrow comparison layout,
Polish controls, and restarting the server with a saved paused queue before explicit resume.
It recorded no script errors or external browser requests. English and Polish packaged guides
match their source files by byte.

The public comparison baseline remains 0.29.13. Native Windows installer qualification and a
representative owner trial are pending for the release. The checks here used synthetic material
and isolated state.
