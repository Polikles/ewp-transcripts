# First Windows fixes and local verification — 2026-12-30

The [agreed plan](2026-12-29-windows-work-plan.md) and [task list](../../TODO.md#windows-trial-follow-up)
cover the complete request. This checkpoint covers local work from `ca1e29744a5e429d725e65ece2c5d610bc619c36`
through `91083f9`. Public 0.29.13, the installed internal 0.30.0 and the website are unchanged.
No push, CI, installer, live provider call, GPU inference or private course data was involved.

## What changed and how to check it

| Tasks | Changes | Observed result and limits |
| --- | --- | --- |
| WIN-01 · `7c88be5` | Each file starts separately. Confirm common-prefix tracks before the plan. More than two candidates get individual checkboxes. Keep 2–6 selected tracks together and every unchecked item separate. | Chromium tested separate and grouped recordings, including subsets of four. Reopening retains the selection. Staging still needs a confirmed plan. |
| WIN-02 · `3f0353f` | Save an invalid ID as an editable draft in workspace format 6. Keep the close guard during media inspection and on write failure. | Rejection, autosave, explicit save, prepare-close, reload, editing and replanning passed. An injected write failure kept work open. The specific original close failure remains unexplained. |
| WIN-03 · `82401d9` | Update the open editor in place when saving. Keep edits made while an older reply is pending. | Source and translation fields kept focus. A delayed translation save preserved the newer text, selection, history and reloaded value. |
| WIN-04 · `7f6e790` | Open saved projects above the queue or create one with a name and results directory. Save the active project before changing queues. New sidebar projects use the managed `workstate/` catalog. | Switched between a staged queue with an edited source and another pending selection. Reload restored the correct project. There was no automatic start. Native Windows also switched projects and reopened pending work. |
| WIN-07–08 · `996bb50`, `9d80e3c` | Keep original Windows paths. Reuse unchanged fingerprints on save and catalog reads. Recheck sources on restore and before processing. Hold Windows read handles for active tracks. | The Windows test retained the input path after restart. A separate Windows file-sharing check allowed a reader, blocked write, rename and deletion, rejected a conflicting writer and released handles on cancellation. Browser uploads still require managed copies. |
| WIN-10–13 · `1842a91`, `2a58fbe` | Use a WPF-owned file dialog and WebView2 file objects for drops. Show progress during media intake, probing, planning and staging. Show one shortened filename per line with full names available. | Chromium checked a simulated drop and picker response through the same intake adapter, including a non-ASCII filename. Physical Explorer drop, picker clarity on the affected display and other blocking actions remain open. |
| WIN-14, WIN-16–18 · `f658e2a`, `d269bc6`, `91083f9` | Keep the edited area visible, clear the focus outline, disable spellchecking and show read-only source speakers during translation. | Both split actions deep in 24 blocks moved the focused control by less than 50 CSS pixels. Label clearance was positive in EN/PL and light/dark. Renamed speakers came from the matching revision. An unrelated source fell back to the speaker ID. |
| WIN-15 · `a4a6da8` | Join adjacent blocks across sections. Ask before changing speaker attribution and keep the original word boundaries for undo. | Tested cancellation and approval for different speakers, single-block sections, undo/redo, save, reopen, playback position, preview and TXT/SRT export. Audio retention after a video import is a separate task. |
| WIN-19–20 · `f085bbe`, `f658e2a` | Use the session, environment and saved OS key in that order. Restrict automatic text-key use to built-in OpenRouter addresses. Keep upload consent separate. Center the status light. | Credential and provider doubles exercised checks and explicit session choices. Clearing the session suppresses automatic stored-key lookup until activation or restart. Both connection controls stayed centered in three states. |
| WIN-21 · `ab53ca8` | Center adjacent actions and use the space available after zoom for the stage bar and panels. | All 128 measured combinations passed in Chromium. Remaining dialogs and physical display behavior still need inspection. |

Help updates accompany the changes. `a49235e` synchronizes the numbered quick guide, saved
key behavior, backup paths and save format guidance in EN and PL.

## Reproduction and verification

The 0.30.0 comparison used an isolated copy of the pre-change code. The installed server,
workspace, main script and translation editor matched those sources. With two synthetic
names like `Lecture  - Part A.wav` and `Lecture  - Part B.wav`, automatic grouping kept the
spaces before the hyphen and produced a rejected ID. The translation field also lost focus
after a single character and an autosave. The rejected plan alone still allowed closing.
Keep WIN-02 open for any additional state that caused the original save error.

- **WSL, Ubuntu-ProjectB.** Ruff and formatting passed on 343 files. mypy passed on 138
  source files. Pytest reported 1,665 passed, 53 skipped and two known multiprocessing
  warnings. The pre-change run had 1,647 passed, 52 skipped and the same two warnings.
- **Local Chromium.** The disposable GUI service passed all nine phases of
  `tools/check_gui_plan_recovery.py` (projects, tracks, drop, rejection, save, restore,
  race, variations and editors). Save and restore shared a test directory across a service
  restart. Reran the editor phase and Ruff after adding the final outline measurement.
  `check_gui_zoom_controls.py` covered 25–500% controls and eight views at 960 and 1920
  pixels, 100% and 200%, both languages and both themes. `check_gui_zoom_scroll.py`
  checked the transition around 175%. The tests used synthetic input and loopback only.
- **Windows WPF and WebView2.** Built the isolated desktop host from `7f6e790` using
  .NET SDK 10.0.405 in WSL. Ran it with the local source and existing Windows runtime
  dependencies in a disposable installation and profile. Repeated with the final renderer
  and help at `a49235e`. Both runs passed 82 checks on save and 80 after full shutdown and
  restart. This included native zoom and scrolling, project switching, path retention,
  recovery and close guards. Removed temporary Windows trials and their WebView2 profiles.
  The installed application and the source recordings were left in place.

### Storage measurements

The WSL desktop-path handler received sparse synthetic files. Selection read the logical
contents to fingerprint each file. Saving and catalog checks reused unchanged fingerprints.
Reopening rechecked the inputs.

| Selection | Logical bytes | Initial selection | Save and catalog |
| --- | ---: | ---: | ---: |
| 2 files | 2,800,000,000 | 1.86 s | 0.012 s |
| 77 files | 119,999,999,950 | 68.75 s | 0.139 s |

Reload took 60.94 s for the 77 files. Both saves together left 41,238 bytes outside the
inputs and no managed media copy. This measures path selection and recovery with sparse
files. Decoding, actual Windows disk speed, GPU ASR and output growth require separate tests.

## Remaining work

1. Complete WIN-05–06. Preserve older saves, route intermediates to app-managed storage
   and separate ASR, exports and retained audio under the selected results root.
2. Implement WIN-09 before WIN-22. Check playback after reopen, the project opt-out,
   exclusive versus shared files and the backup warning with disposable projects.
   The planned deletion behavior is still unavailable. Avoid deleting files based on
   directory location alone.
3. Finish the native checks listed above. Keep the music assessment and publication-safe
   screenshots in the backlog. The restricted collection remains private.
