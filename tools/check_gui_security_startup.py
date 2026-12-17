"""Run complete served-JavaScript startup and provider UI regressions on a disposable server.

Requires isolated Playwright. Provider metadata/check requests are synthetic loopback responses;
all external browser requests are blocked. Never point this at an owner's working session.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--confirm-disposable-service", action="store_true", required=True)
    args = parser.parse_args()
    assert urlsplit(args.url).hostname in {"127.0.0.1", "localhost"}
    args.output.mkdir(parents=True, exist_ok=True)
    errors, external, routed = [], [], []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(viewport={"width": 960, "height": 1080})
        # Exercise the real JS lifecycle bridge. WPF/Win32 remain owner Windows checks.
        context.add_init_script("""window.chrome=window.chrome||{};
          window.__nativeReplies=[];
          window.chrome.webview={addEventListener:(name,fn)=>{window.__nativeReceive=fn},
            postMessage:value=>{window.__nativeReplies.push(value);
              if(value.type==='privacy-check')queueMicrotask(()=>window.__nativeReceive({data:{
                type:'privacy-result',id:value.id,ok:true,repaired:false}}))}};""")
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
        page.route(
            "**/api/v1/providers/routes",
            lambda route: route.fulfill(
                json={
                    "routes": [
                        {
                            "selection": route.request.post_data_json["model"] + "|synthetic",
                            "name": "Synthetic provider",
                            "route": "synthetic",
                        }
                    ]
                }
            ),
        )
        page.route(
            "**/api/v1/providers/models",
            lambda route: route.fulfill(
                json={
                    "models": [
                        {"id": "synthetic/translation", "name": "Synthetic translation"},
                        {"id": "synthetic/alternative", "name": "Alternative translation"},
                    ]
                }
            ),
        )

        def check_route(route):
            routed.append(route.request.post_data_json)
            route.fulfill(json={"model": route.request.post_data_json["model"]})

        page.route(re.compile(r"/api/v1/(corrections|translations)/check$"), check_route)
        page.goto(args.url)
        page.wait_for_function(
            "()=>automaticRecoveryReady && !workspaceRestoreBusy && !workspaceAutosaveBusy"
        )
        expect(page.locator("#application-version")).not_to_have_text("Loading…")
        expect(page.locator("#api-version")).not_to_have_text("Loading…")
        expect(page.locator("[data-gui-stage]")).to_have_count(8)
        cases = ["full served script initializes navigation/version/autorecovery"]
        for locale in ("en", "pl"):
            page.locator("#gui-locale").select_option(locale)
            for theme in ("light", "dark"):
                page.locator("#gui-theme").select_option(theme)
                for stage in ("workspace", "correction", "review", "translation", "settings"):
                    page.locator(f'[data-gui-stage="{stage}"]').click()
                    assert page.locator("main > section:visible").count() == 1
                cases.append(f"{locale}/{theme}: workflow sections and sidebar")
        page.locator("#gui-locale").select_option("en")
        saved_routes = {}
        for prefix, stage in (("correction", "correction"), ("translation", "translation")):
            page.locator(f'[data-gui-stage="{stage}"]').click()
            page.locator(f"#{prefix}-workflow .provider-settings").evaluate("e=>e.open=true")
            provider = page.locator(f"#{prefix}-provider")
            provider.select_option("openrouter")
            if prefix == "translation":
                page.locator("#translation-load-models").click()
                page.locator("#translation-cloud-models").select_option("synthetic/translation")
            stored = page.locator(f"#{prefix}-provider-route")
            box = stored.locator("..")
            expect(box).to_be_visible()
            box.locator("button").click()
            model = page.locator(f"#{prefix}-model").input_value()
            selection = model + "|synthetic"
            box.locator("select").select_option(selection)
            expect(stored).to_have_value(selection)
            page.evaluate(
                """async ({prefix,model})=>queuePost(`/api/v1/${prefix==='correction'?
                'corrections':'translations'}/check`,{provider:'openrouter',model})""",
                {"prefix": prefix, "model": model},
            )
            assert routed[-1]["provider_route"] == selection
            if prefix == "correction":
                page.evaluate(
                    "correctionModelPreset.value=correctionModelInput.value==='google/gemini-2.5-flash'"
                    "?'google/gemini-2.5-flash-lite':'google/gemini-2.5-flash';"
                    "correctionModelPreset.dispatchEvent(new Event('change',{bubbles:true}))"
                )
            else:
                page.locator("#translation-cloud-models").select_option("synthetic/alternative")
            expect(stored).to_have_value("")
            provider.select_option("lm-studio")
            expect(box).to_be_hidden()
            provider.select_option("openrouter")
            expect(box).to_be_visible()
            if prefix == "translation":
                page.locator("#translation-cloud-models").select_option("synthetic/alternative")
            box.locator("button").click()
            saved_routes[prefix] = page.locator(f"#{prefix}-model").input_value() + "|synthetic"
            box.locator("select").select_option(saved_routes[prefix])
            cases.append(prefix + ": explicit route binding/model invalidation/provider visibility")
        candidate = "<img src=x onerror=alert(1)>.json"
        page.evaluate(
            "candidate=>clearCorrectionForResult('','',{correction:{path:candidate}})", candidate
        )
        assert page.locator("#correction-summary img").count() == 0
        expect(page.locator("#correction-summary td").first).to_have_text(candidate)
        page.evaluate("clearCorrectionForResult('','',{})")
        cases.append("F03: hostile candidate basename remains literal text")
        page.locator('[data-gui-stage="settings"]').click()
        page.locator("#check-telemetry").click()
        expect(page.locator("#telemetry-status")).to_contain_text("disabled")
        page.evaluate("window.__nativeReceive({data:{type:'prepare-close',id:'synthetic-close'}})")
        page.wait_for_function(
            "()=>window.__nativeReplies.some(v=>v.type==='lifecycle-result'&&v.id==='synthetic-close')"
        )
        close = page.evaluate("window.__nativeReplies.find(v=>v.id==='synthetic-close')")
        assert close["ok"] and close["ready"] and not close["dirty"], close
        cases.append("native JS bridge: save-before-close ready/clean")
        page.reload()
        page.wait_for_function("()=>automaticRecoveryReady && !workspaceRestoreBusy")
        assert page.evaluate("guiQueueJobs.every(j=>j.status!=='running')")
        for prefix, selection in saved_routes.items():
            expect(page.locator(f"#{prefix}-provider-route")).to_have_value(selection)
        assert not errors and not external, (errors, external)
        cases.append("reload restores workspace without starting queue")
        result = {
            "result": "PASS",
            "cases": cases,
            "page_errors": errors,
            "external_browser_requests": external,
            "provider_requests": "synthetic only",
            "windows_native_execution": False,
            "chromium": browser.version,
        }
        (args.output / "browser-report.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
        browser.close()


if __name__ == "__main__":
    main()
