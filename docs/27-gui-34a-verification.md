# Responsive interface verification

This maintainer guide covers layout, keyboard access and preservation of editing behavior.
It is separate from ASR accuracy and actual platform/runtime qualification.

## Implemented scope and compatibility

| Existing surface | Change | Preserved boundary |
| --- | --- | --- |
| Transcription queue | Correct six column widths; wrap markers inside their cells; labeled focusable local scroll region and keyboard hint | Existing table, removal selection, per-job status/settings, full filenames and actions |
| Correction/review/translation/semantic queues | Stack action under identity below 48rem; constrain checkbox width | Existing selection sets, item actions, active editor and stage states |
| Source review | Stack speaker/text below 48rem; allow grid children to shrink | Same control IDs/bindings, selection isolation, speakers, anchors, timing, dirty draft, Preview/Apply/export |
| Review recovery | Fit control groups to available width | Prepare/Preview, Save/Restore, Undo/Redo and Clear remain available |
| Translation/provider/workspace actions | Allow wrapped buttons, growing feedback space and connection-status wrapping | Same actions, source/target ownership, consent, credentials, recovery and cleanup |

No JavaScript workflow, application-service, schema, export-renderer or palette changes.
No navigation shell or right-context panel is introduced. Future shell work must retain these
functions when columns reflow. No page-level horizontal clipping is added.

## Repeating the optional browser check

Use an isolated Playwright environment and dedicated `mktemp -d` root. Run a separate disposable
`LocalGuiServer` using `WebConfiguration.create(port=8765)`, default `ApplicationConfig` with
its work root inside that temporary directory, and `XDG_STATE_HOME` there. Never point this
check at an operator's active GUI: it clears inactive queue state and writes test artifacts.
Keep the server running while executing, with the browser binaries outside the application env:

```bash
PLAYWRIGHT_BROWSERS_PATH="$gui_tmp/browsers" "$gui_tmp/browser-env/bin/python" \
  tools/check_gui_layout.py --url http://127.0.0.1:8765 --output "$gui_tmp/after"
```

`--baseline` captures measurements without imposing new geometry requirements or publishing a
revision. Run it against the base checkout for comparison. Each output directory must be new.
After recording content-free outcomes, stop the disposable server and remove the temporary root.
The regular quality gate remains `make check`; the optional browser tool has its own Ruff check.

## Manual regression scenarios

1. Record the tested full `git rev-parse HEAD`, Windows/browser
   version, WSL distribution, launch command and URL. Use synthetic material where recognition quality is outside the test scope.
2. Use two completed canonical results with a dedicated temporary output root. Import both;
   inspect queue identity/status and batch selection independently of the open editor.
3. Check desktop, 960 × 1080 half-screen, 768/720px, 900 × 1440 portrait, and actual browser zoom
   through 200%. At about 390px check monitoring/simple actions. Scroll the table locally and
   reach rightmost actions by keyboard; check focus, status text and wrapped feedback.
4. Edit source text, isolate selected words, reassign a speaker, Preview, explicitly Apply and
   export. Source exports must remain usable before translation. Check the other file independently.
5. Open a separate semantic review, edit a target, and confirm its source remains unchanged.
6. Save work, stop/restart the GUI, select the saved catalog and restore. Confirm the queue,
   saved source/target drafts and prior immutable exports remain intact. Record PASS/FAIL and SHA.
