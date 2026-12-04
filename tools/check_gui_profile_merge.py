"""Exercise profile merge and save-close against a disposable, model-free loopback service."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from playwright.sync_api import sync_playwright


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--fixture-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--confirm-disposable-service", required=True, action="store_true")
    args = parser.parse_args()
    assert urlsplit(args.url).hostname in {"127.0.0.1", "localhost"}
    root = args.fixture_root / ("profile-cases-" + uuid4().hex[:8])
    root.mkdir(parents=True)
    args.output.mkdir(parents=True, exist_ok=True)
    profile = json.loads(
        (
            Path(__file__).resolve().parents[1]
            / "tests/manual/profile-transfer-v1/ewp-profile-test-v1.json"
        ).read_text()
    )
    errors, external, cases = [], [], []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context()
        context.add_init_script("""window.chrome=window.chrome||{};window.testNativeReplies=[];
          window.chrome.webview={addEventListener:(name,fn)=>{window.testNativeReceive=fn},
          postMessage:value=>window.testNativeReplies.push(value)};""")
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.route(
            "**/*",
            lambda route: (
                route.continue_()
                if urlsplit(route.request.url).hostname in {"127.0.0.1", "localhost"}
                else (external.append(route.request.url), route.abort())
            ),
        )
        page.goto(args.url)

        def ready():
            page.wait_for_function(
                "()=>automaticRecoveryReady&&!workspaceRestoreBusy&&"
                "!workspaceAutosaveBusy&&!workspaceExplicitSaveBusy&&!userProfileBusy"
            )

        def snapshot():
            return page.evaluate("""()=>({id:activeWorkspaceId,name:activeWorkspaceName,
              key:activeWorkspaceKey,selected:workspaceList.value,storage:activeWorkspaceStorageDirectory,
              jobs:guiQueueJobs.map(j=>[j.job_id,j.status]),media:collectPendingGuiMedia().length})""")

        def close_ready(tag):
            page.evaluate(
                "tag=>window.testNativeReceive({data:{type:'prepare-close',id:tag}})", tag
            )
            page.wait_for_function(
                "tag=>window.testNativeReplies.some(v=>v.type==='lifecycle-result'&&v.id===tag)",
                arg=tag,
            )
            result = page.evaluate("tag=>window.testNativeReplies.find(v=>v.id===tag)", tag)
            assert result["ok"] and not result["dirty"], result

        def imported(document):
            page.locator("#user-profile-file").set_input_files(
                {
                    "name": "synthetic-profile.json",
                    "mimeType": "application/json",
                    "buffer": json.dumps(document).encode(),
                }
            )
            ready()
            assert not page.locator("#user-profile-status").inner_text().startswith("GUI_")

        ready()
        before = snapshot()
        imported(profile)
        assert snapshot() == before
        imported(profile)
        assert snapshot() == before
        close_ready("close-after-import")
        cases.append("repeat-import-preserves-active-work-and-close")
        imported_key = page.evaluate("""()=>[...workspaceList.options].find(
          o=>o.dataset.name==='EwP TEST - brak nagrania').value""")
        page.select_option("#workspace-list", imported_key, force=True)
        selected = snapshot()
        assert selected["key"] == before["key"] and selected["id"] == before["id"]
        close_ready("close-selected-unavailable-import")
        assert snapshot() == selected
        page.select_option("#workspace-list", "", force=True)
        close_ready("close-save-as-new-selected")
        assert snapshot()["id"] == before["id"]
        cases.append("selection-and-save-as-new-do-not-redirect-close")

        # Explicit Save into the selected imported record is deliberate. Subsequent import
        # must preserve that local edition, including its ordinary timestamp/fields change.
        page.select_option("#workspace-list", imported_key, force=True)
        page.evaluate("()=>document.querySelector('#save-workspace').click()")
        ready()
        assert snapshot()["id"] != before["id"]
        edited = snapshot()
        imported(profile)
        assert snapshot() == edited
        close_ready("close-edited-import")
        page.reload()
        ready()
        assert snapshot()["id"] == edited["id"]
        imported(profile)
        assert snapshot()["id"] == edited["id"]
        names = page.evaluate(
            "()=>[...workspaceList.options].map(o=>o.dataset.name).filter(Boolean)"
        )
        assert names.count("EwP TEST - brak nagrania") == 1
        cases.append("explicit-save-restart-and-reimport-preserve-one-record")

        # Selected files must survive before Plan processing, including an import in between.
        audio = args.fixture_root / "episode.wav"
        assert audio.is_file(), "Use the synthetic progress fixture's generated WAV"
        page.locator("#workflow input[type=file]").set_input_files(audio)
        page.wait_for_function("()=>collectPendingGuiMedia().length===1&&!guiMediaImportBusy")
        ready()
        selected_media = snapshot()["media"]
        imported(profile)
        close_ready("pending-media-after-profile")
        page.reload()
        ready()
        assert snapshot()["media"] == selected_media == 1
        cases.append("unplanned-media-survives-import-close-and-restart")

        # Actual GUI exports include current fields and any earlier settings snapshot.
        for _ in range(2):
            exported = page.evaluate("async()=> (await saveUserProfile()).profile")
            imported(exported)
            imported(profile)
        names_before = page.evaluate(
            "()=>[...workspaceList.options].map(o=>o.dataset.name).filter(Boolean)"
        )
        exported = page.evaluate("async()=> (await saveUserProfile()).profile")
        imported(exported)
        assert page.evaluate(
            "()=>[...workspaceList.options].map(o=>o.dataset.name).filter(Boolean).sort()"
        ) == sorted(names_before)
        close_ready("repeated-real-export-import")
        cases.append("real-gui-export-current-fields-and-repeat-reimport")

        for catalog in ("default", "custom"):
            storage = "" if catalog == "default" else str(root / "custom-saved")
            active = page.evaluate(
                """async ({storage,name})=>{
              const p=await workspacePost('/api/v1/workspaces/save',{
                name,current_step:'workspace-heading',fields:{'workflow-language':'en'}},
                {storageDirectory:storage,feedback:false});
              displayWorkspaceName(p.workspace.name);activateWorkspace(p.workspace,storage);
              await refreshWorkspaces(activeWorkspaceKey,{feedback:false});return activeWorkspaceId;
            }""",
                {"storage": storage, "name": f"Synthetic {catalog} {root.name}"},
            )
            # A different output/destination cannot move an already active default catalog.
            page.evaluate(
                """directory=>{workspaceDirectory.value=directory;}""",
                str(root / "other-save-location"),
            )
            imported(profile)
            close_ready(f"close-{catalog}")
            assert snapshot()["id"] == active and snapshot()["storage"] == storage
            page.reload()
            ready()
            assert snapshot()["id"] == active and snapshot()["storage"] == storage
            cases.append(f"{catalog}-catalog-stays-active-after-destination-change-and-restart")

        # Change the list during an in-flight autosave and during an import/list refresh.
        page.route(
            "**/api/v1/workspaces/save",
            lambda route: (page.wait_for_timeout(250), route.continue_()),
        )
        pending = page.evaluate("""()=>{window.profileTestSave=saveAutomaticWorkspace(true);
          return workspaceAutosaveBusy;}""")
        assert pending
        page.select_option("#workspace-list", "", force=True)
        ready()
        assert snapshot()["selected"] == ""
        close_ready("close-after-save-selection-race")
        cases.append("in-flight-autosave-retains-new-selection")
        page.unroute("**/api/v1/workspaces/save")
        assert not errors, errors
        assert not external, "Unexpected external browser request"
        assert not snapshot()["jobs"], "Profile import must not stage/start work"
        browser.close()
    (args.output / "profile-merge.json").write_text(
        json.dumps(
            {
                "status": "PASS",
                "cases": cases,
                "page_errors": len(errors),
                "external_requests": len(external),
                "scope": (
                    "Disposable Chromium, synthetic data and native lifecycle-message adapter; "
                    "no Windows/ML qualification."
                ),
            },
            indent=2,
        )
        + "\n"
    )
    print(f"PASS: {len(cases)} profile merge/save-close browser cases")


if __name__ == "__main__":
    main()
