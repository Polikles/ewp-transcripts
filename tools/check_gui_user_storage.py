"""Synthetic local GUI storage check; use only the disposable owned service."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--fixture-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--confirm-disposable-service", action="store_true", required=True)
    args = parser.parse_args()
    assert urlsplit(args.url).hostname == "127.0.0.1"
    args.output.mkdir(parents=True, exist_ok=True)
    cases, errors, external = [], [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route(
            "**/*",
            lambda r: (
                r.continue_()
                if urlsplit(r.request.url).hostname == "127.0.0.1"
                else (external.append(r.request.url), r.abort())
            ),
        )
        page.goto(args.url)
        page.wait_for_function("()=>automaticRecoveryReady && guiUserStorageLocations !== null")
        page.wait_for_function(
            "()=>[...document.querySelectorAll('.dictionary-picker select')]"
            ".every(e=>e.options.length===3)"
        )
        locations = page.evaluate("()=>guiUserStorageLocations")
        assert Path(locations["profiles"]) == args.fixture_root / "program/profiles"
        assert Path(locations["dictionaries"]) == args.fixture_root / "program/dictionaries"
        assert page.locator("#library-select option").count() == 5
        assert page.locator("#dictionary-output-root").input_value() == locations["dictionaries"]
        cases.append("Automatic built-in catalogs in correction/translation/library: PASS")
        selected = (
            page.locator(".dictionary-picker select")
            .first.locator("option")
            .nth(2)
            .get_attribute("value")
        )
        page.evaluate(
            "v=>{const s=document.querySelector('.dictionary-picker select');"
            "s.value=v;s.dispatchEvent(new Event('change'));}",
            selected,
        )
        page.evaluate("()=>document.dispatchEvent(new Event('ewp-library-changed'))")
        page.wait_for_function(
            "v=>document.querySelector('.dictionary-picker select').value===v", arg=selected
        )
        assert page.locator("#correction-dictionary").input_value() == selected
        cases.append("Catalog refresh preserves selected dictionary: PASS")
        page.evaluate(
            "v=>{workflowOutput.value=v;"
            "workflowOutput.dispatchEvent(new Event('change',{bubbles:true}));}",
            str(args.fixture_root / "another-output"),
        )
        assert page.locator("#dictionary-output-root").input_value() == locations["dictionaries"]
        cases.append("Changing media output leaves dictionary workspace unchanged: PASS")
        assert page.locator("#user-profile-dictionaries").is_checked()
        page.locator("#user-profile-name").evaluate(
            "e=>{e.value='Profil_DS';e.dispatchEvent(new Event('input'));}"
        )
        page.locator("#user-profile-save").evaluate("button=>button.click()")
        profile_path = Path(locations["profiles"]) / "Profil_DS.json"
        page.wait_for_function(
            "()=>document.getElementById('user-profile-status').textContent"
            ".includes('saved on this computer')"
        )
        assert profile_path.is_file()
        profile = json.loads(profile_path.read_text())
        assert len(profile["dictionaries"]) == 4
        page.wait_for_function("()=>!userProfileBusy")
        with page.expect_download() as downloaded:
            page.locator("#user-profile-export").evaluate("button=>button.click()")
        assert downloaded.value.suggested_filename == "Profil_DS.json"
        cases.append("Named profile save and browser download use Profil_DS.json: PASS")
        assert all(
            ".editions" not in Path(item["source_path"]).parts for item in profile["dictionaries"]
        )
        assert all(
            Path(item["source_path"]).parent.name in {"correction-pl", "translation-pl-en"}
            for item in profile["dictionaries"]
        )
        cases.append("Dictionary edition folders identify project and language: PASS")
        cases.append("Saved profile in profiles; four dictionary editions embedded: PASS")
        for locale in ["pl", "en"]:
            profile["preferences"]["locale"] = locale
            for _ in range(2):
                page.evaluate(
                    "async profile=>withUserProfileOperation(async()=>applyUserProfile("
                    "await queuePost('/api/v1/profile/import',{profile})))",
                    profile,
                )
                page.wait_for_function(
                    "()=>document.querySelector('#library-select').options.length===5"
                )
                assert page.locator("#library-directory").input_value() == locations["dictionaries"]
        files = list(Path(locations["dictionaries"]).rglob("*.json"))
        assert len(files) == 4
        cases.append(
            "Repeated EN/PL profile imports preserve exact editions without duplicates: PASS"
        )
        legacy = json.loads(json.dumps(profile))
        legacy.update(name="Legacy snapshots", fields={})
        snapshot = {
            "workspace_id": "ad75d115-eccf-4121-b760-4e209be3acb2",
            "name": "Synthetic catalog copies",
            "saved_at": "2026-12-01T00:00:00Z",
            "current_step": "workspace-heading",
            "fields": {"workflow-language": "pl"},
        }
        latest = {
            **snapshot,
            "saved_at": "2026-12-02T00:00:00Z",
            "fields": {"workflow-language": "en"},
        }
        legacy["workspaces"] = [snapshot, latest, latest]
        for _ in range(3):
            result = page.evaluate(
                "async profile=>{const r=await queuePost('/api/v1/profile/import',{profile});"
                "await withUserProfileOperation(()=>applyUserProfile(r));return r;}",
                legacy,
            )
            assert result["consolidated_workspaces"] == 2
            assert len(result["profile"]["workspaces"]) == 1
            assert result["profile"]["workspaces"][0]["fields"]["workflow-language"] == "en"
        page.reload()
        page.wait_for_function("()=>automaticRecoveryReady && guiUserStorageLocations !== null")
        result = page.evaluate("profile=>queuePost('/api/v1/profile/import',{profile})", legacy)
        assert result["imported_workspaces"] == 1
        cases.append(
            "Legacy conflicting catalog snapshots import repeatedly across reload "
            "without duplicate: PASS"
        )
        page.locator("#user-profile-name").evaluate(
            "e=>{e.value='Other';e.dispatchEvent(new Event('input'));}"
        )
        page.locator("#user-profile-save").evaluate("button=>button.click()")
        page.wait_for_function("()=>!userProfileBusy")
        assert (Path(locations["profiles"]) / "Other.json").is_file()
        page.reload()
        page.wait_for_function("()=>automaticRecoveryReady && guiUserStorageLocations !== null")
        page.wait_for_function(
            "()=>[...document.querySelectorAll('.dictionary-picker select')]"
            ".every(e=>e.options.length===3)"
        )
        assert profile_path.is_file()
        assert page.locator("#user-profile-name").input_value() == "Other"
        page.locator("#user-profile-load").evaluate("button=>button.click()")
        page.wait_for_function("()=>!userProfileBusy")
        assert page.locator("#user-profile-name").input_value() == "Other"
        cases.append("Separate named snapshots and last-profile selection survive reload: PASS")
        for locale in ["en", "pl"]:
            response = page.request.get(args.url.rstrip("/") + "/help/backups?lang=" + locale)
            assert (
                response.status == 200
                and "profiles" in response.text()
                and ".workspace.json" in response.text()
            )
        cases.append("EN/PL offline backup guide is served with data-transfer instructions: PASS")
        cases.append(
            "Reload restores automatically populated lists and leaves profile file intact: PASS"
        )
        page.screenshot(path=str(args.output / "storage-catalog.png"), full_page=False)
        browser.close()
    report = {
        "result": "PASS" if not errors and not external else "FAIL",
        "cases": cases,
        "javascript_errors": errors,
        "external_page_requests": external,
        "scope": "Synthetic owned loopback GUI only; no model, cloud or user files",
    }
    (args.output / "browser-evidence.json").write_text(json.dumps(report, indent=2) + "\n")
    assert report["result"] == "PASS", report
    print(
        f"PASS: {len(cases)} storage browser scenarios; "
        "zero JavaScript errors/external page requests"
    )


if __name__ == "__main__":
    main()
