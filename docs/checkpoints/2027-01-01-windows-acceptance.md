# Windows acceptance and release VM handoff — 2027-01-01

## Workstation observations

The owner accepted the remaining Windows items on [0.31.4](2026-12-31-stage-exports.md).
This closes the 22-item [Windows checklist](../../TODO.md#windows-trial-follow-up).

- **WIN-02** A false filename pattern match had caused a path rejection that prevented
  saving work. The owner confirmed the problem is resolved. Earlier isolated tests did
  not reproduce the original failure.
- **WIN-11 and WIN-12** The expanded Explorer drop area and progress feedback work.
- **WIN-21** The owner accepted the general layout after two additional recordings.
  The specific follow-up concerns spacing inside the sidebar recording player.
- Single-speaker stereo fallback, waiting job edits, active project deletion with
  shared-file protection, and listening to review blocks after reopening all passed.
- Paragraph breaks looked appropriate on three recordings lasting 30–60 minutes each.
  Retain the earlier automated long-transcript checks separately. This trial does not
  establish a manual multi-hour result.
- The raw TXT in `asr/` matched the optional TXT in `exports/asr/` byte for byte
  in the inspected project. The queue also exported SRT. The manual report did not
  include a separate acceptance result for LLM and verified manual batch exports.
  The [automated 0.31.4 export checks](2026-12-31-stage-exports.md) still apply.

## Changes after the installed build

- `b99dd6a` explains automatic TXT and explicitly selected output formats in English,
  Polish and both offline copies. The guide and batch suites passed 50 tests.
- `271eacd` adds padding and vertical spacing inside the playback panel. The panel
  remains below the queue in the left column. Chromium clipped the speed menu in
  the first padded layout. Narrow players now scale their native controls within the
  available space. The regression test measures the panel, gaps and player size and
  clicks the native menu. It replaces a fixed 300-pixel minimum inherited from the
  wider player layout, which could not fit the existing 224-pixel sidebar.
- In WSL, Chromium passed 72 player layouts across EN/PL, both themes, 100/150/200%
  zoom and six viewport widths (390, 900, 960, 1280, 1440 and 1920). The native menu
  opened at all six widths and changing playback speed worked. The separate layout
  run passed 128 stage combinations and zoom control checks. Test audio was synthetic.
  The updated panel has not been installed or retested in the owner's WebView2.
- A separate end-to-end playback test opened two synthetic results in review and
  checked seeking to a timed block, native speed changes, range requests, pausing
  when leaving review and restoring position after switching recordings.
- The WSL archive of `6d5f226` passed 1,694 offline tests with 53 skips and two known
  fork warnings in the concurrent revision test. Ruff and formatting passed on 349
  files and mypy on 144 source files. Documentation links and all 22 Windows entries
  were checked. The final evidence update changes this record only.

## Release preparation

The last public baseline is `v0.29.13` at `9595b41a7adc6060477e168f07b309b2d6e02667`.
The workstation review covered the full range from that tag through `271eacd`, including
the internal 0.30.0 and 0.31.0, 0.31.1, 0.31.2, 0.31.3 and 0.31.4 changelog entries.
The remaining handoff commits update planning, acceptance evidence and release copy.

1. On the release VM, check the exact final source against the public tag, including
   changes made after this handoff. Assign a fresh version and retain all internal
   changelog sections. The tested 0.31.4 kit remains unchanged.
2. Review [Unreleased](../../CHANGELOG.md#unreleased) and the [English release draft](2027-01-01-release-body-draft.md).
   Pin the guide links in the draft to the new tag when preparing the release.
3. Apply the [release checklist](../RELEASE_CHECKLIST.md) and [policy](../RELEASE_POLICY.md)
   to the new candidate. Recheck storage, workspace format 6 backup guidance and
   the packaged sidebar player. No new installer was built during the handoff.
4. This handoff covers source delivery. Public release approval and any website work
   remain separate. Keep the published privacy policy v2 unchanged pending review.

After release preparation, follow the [agreed order](../99-roadmap-v2.md#agreed-work-order).
PRIV-LOC-01 comes first. The additional speech detector remains a feasibility assessment.
