"""Delete only this tool's synthetic saved-work files and exercise automatic save-close.

Run against an explicitly disposable loopback GUI with isolated state. No model/provider calls.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from playwright.sync_api import sync_playwright


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--fixture-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--confirm-disposable-service", action="store_true", required=True)
    args = parser.parse_args()
    assert urlsplit(args.url).hostname in {"127.0.0.1", "localhost"}
    args.output.mkdir(parents=True, exist_ok=True)
    root = args.fixture_root / ("missing-workspace-cases-" + uuid4().hex[:8])
    root.mkdir(exist_ok=True)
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
                "()=>automaticRecoveryReady&&!workspaceRestoreBusy&&!workspaceAutosaveBusy"
            )

        def close_ready(tag):
            page.evaluate(
                "tag=>window.testNativeReceive({data:{type:'prepare-close',id:tag}})", tag
            )
            page.wait_for_function(
                "tag=>window.testNativeReplies.some(v=>v.type==='lifecycle-result'&&v.id===tag)",
                arg=tag,
            )
            return page.evaluate(
                "tag=>window.testNativeReplies.find(v=>v.type==='lifecycle-result'&&v.id===tag)",
                tag,
            )

        ready()
        for case in (
            "deleted-file-live",
            "empty-output-live",
            "empty-output-restart",
            "custom-folder-restart",
            "unavailable-record",
            "damaged-record",
        ):
            target = root / case
            target.mkdir()
            output = target / "outputs"
            output.mkdir()
            storage = target / "saved" if case == "custom-folder-restart" else output
            storage.mkdir(exist_ok=True)
            source = output / "old_results.json"
            source.write_text("{}")
            saved = page.evaluate(
                """async ({output,storage,source,name})=>{
              workflowOutput.value=output;workspaceDirectory.value=storage===output?'':storage;
              document.querySelector('#review-result-path').value=source;
              const payload=await workspacePost('/api/v1/workspaces/save',{
                name,current_step:'workspace-heading',fields:collectWorkspaceFields(),pending_media:[]
              },{storageDirectory:storage,feedback:false});
              displayWorkspaceName(payload.workspace.name);activateWorkspace(payload.workspace,storage);
              await refreshWorkspaces(activeWorkspaceKey,{feedback:false});
              return {id:payload.workspace.workspace_id,file:payload.workspace_file};
            }""",
                {
                    "output": str(output),
                    "storage": str(storage),
                    "source": str(source),
                    "name": case + " " + root.name[-8:],
                },
            )
            checkpoint = Path(saved["file"])
            assert checkpoint.is_relative_to(root)
            original = checkpoint.read_bytes()
            if case == "deleted-file-live":
                checkpoint.unlink()
            elif case == "custom-folder-restart":
                shutil.rmtree(storage)
            elif case == "unavailable-record":
                source.unlink()
            elif case == "damaged-record":
                original = b"damaged synthetic checkpoint: preserve bytes"
                checkpoint.write_bytes(original)
            else:
                for child in output.iterdir():
                    child.unlink()
            if case.endswith("restart") or case in {"unavailable-record", "damaged-record"}:
                page.reload()
                ready()
            result = close_ready(case)
            if not result["ok"]:
                print(
                    page.evaluate(
                        "({status:workspaceAutosaveStatus.textContent,name:workspaceName.value,active:activeWorkspaceId,storage:activeWorkspaceStorageDirectory})"
                    )
                )
            assert result["ok"] and result["ready"] and not result["dirty"], (case, result)
            active = page.evaluate(
                "({id:activeWorkspaceId,storage:activeWorkspaceStorageDirectory})"
            )
            if case in {"unavailable-record", "damaged-record"}:
                assert checkpoint.read_bytes() == original
                assert active["id"] != saved["id"]
            else:
                assert active["id"] == saved["id"]
                assert Path(active["storage"]) == storage
                files = list(storage.glob(f"*--{saved['id']}.workspace.json"))
                assert len(files) == 1, case
                document = json.loads(files[0].read_text())
                if not source.exists():
                    assert not document["fields"].get("review-result-path")
                    assert not page.locator("#review-result-path").input_value()
            assert page.evaluate("guiQueueJobs.every(j=>j.status!=='running')")
            cases.append(case + ": automatic durable close; no manual Save")
        # A real save failure still protects the window; don't convert every error to success.
        page.evaluate("""()=>{window.originalWorkspacePost=workspacePost;
          workspacePost=async(path,...args)=>{
            if(path==='/api/v1/workspaces/save')throw new Error('Synthetic save refused');
            return window.originalWorkspacePost(path,...args)};}""")
        try:
            assert close_ready("save-refused")["ok"] is False
        finally:
            page.evaluate("()=>{workspacePost=window.originalWorkspacePost}")
        cases.append("save error still refuses close")
        assert not errors and not external, (errors, external)
        report = {
            "result": "PASS",
            "cases": cases,
            "page_errors": errors,
            "external_requests": external,
            "provider_calls": 0,
            "private_media_used": False,
            "actual_Windows_WPF_execution": False,
        }
        (args.output / "missing-workspace-report.json").write_text(
            json.dumps(report, indent=2) + "\n"
        )
        print(json.dumps(report, indent=2))
        browser.close()


if __name__ == "__main__":
    main()
