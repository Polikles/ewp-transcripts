"""Exercise the complete GUI and fixed native filter bridge with synthetic Windows replies.

Use a disposable loopback service only. No firewall, AppControl, UAC, model or cloud operation.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

NATIVE_MOCK = """window.chrome=window.chrome||{};
window.__nativeMessages=[];window.__filterMode='disabled';window.__filterReply='normal';
window.__filterRestart=false;window.__heldFilter=null;
window.__sendFilter=m=>{
 let result={status:window.__filterMode,
   desired:['configured','policy-check-required'].includes(window.__filterMode),
   configured:window.__filterMode==='configured'};
 if(window.__filterMode==='policy-check-required')Object.assign(result,{managed:true,stage:'policy-inventory',code:-2147024891});
 if(m.type==='network-filter-verify')result=window.__filterReply==='cancelled'?{status:'cancelled'}:{status:'configured',desired:true,configured:true};
 if(m.type==='network-filter-change'){
   if(window.__filterReply==='cancelled')result={status:'cancelled',desired:false,configured:false};
   else if(window.__filterReply==='unavailable')
     result={status:'unavailable',desired:false,configured:false};
   else if(window.__filterReply==='malformed')
     result={status:'configured',desired:true,configured:false};
   else {window.__filterMode=m.enabled?'configured':'disabled';window.__filterRestart=m.enabled;
     result={status:window.__filterMode,desired:m.enabled,configured:m.enabled};}
 }
 queueMicrotask(()=>window.__nativeReceive({data:{type:'network-filter-result',id:m.id,result,restart_required:window.__filterRestart}}));
};
window.chrome.webview={addEventListener:(name,fn)=>{window.__nativeReceive=fn},postMessage:m=>{
 window.__nativeMessages.push(m);
 if(m.type==='privacy-check')queueMicrotask(()=>window.__nativeReceive({data:{type:'privacy-result',id:m.id,ok:true,repaired:false}}));
 if(m.type==='network-filter-status'||m.type==='network-filter-change'||m.type==='network-filter-verify'){
   if(window.__filterReply==='hold'&&m.type==='network-filter-change')window.__heldFilter=m;
   else window.__sendFilter(m);
 }
}};
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--browser-executable")
    parser.add_argument("--confirm-disposable-service", action="store_true", required=True)
    args = parser.parse_args()
    assert urlsplit(args.url).hostname in {"localhost", "127.0.0.1"}
    args.output.mkdir(parents=True, exist_ok=True)
    errors, external, cases = [], [], []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.browser_executable)

        def new_page(native):
            context = browser.new_context(viewport={"width": 1100, "height": 1000})
            if native:
                context.add_init_script(NATIVE_MOCK)
            page = context.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.route(
                "**/*",
                lambda route: (
                    route.continue_()
                    if urlsplit(route.request.url).hostname in {"localhost", "127.0.0.1"}
                    else (external.append(route.request.url), route.abort())
                ),
            )
            page.goto(args.url)
            page.wait_for_function("()=>automaticRecoveryReady&&!workspaceRestoreBusy")
            expect(page.locator("#application-version")).not_to_have_text("Loading…")
            page.locator('[data-gui-stage="settings"]').click()
            return context, page

        web, page = new_page(False)
        expect(page.locator("#native-network-filter")).to_have_count(0)
        cases.append("ordinary browser: no native-only filter UI or message API")
        web.close()
        native, page = new_page(True)
        toggle = page.locator("#native-network-filter-toggle")
        status = page.locator("#native-network-filter-status")
        refresh = page.locator("#native-network-filter-refresh")
        recovery = page.locator("#native-network-filter-disable")
        expect(toggle).to_be_enabled()
        expect(toggle).not_to_be_checked()
        assert (
            page.evaluate("__nativeMessages.filter(m=>m.type==='network-filter-change').length")
            == 0
        )
        cases.append("initial off; status read does not activate filter")
        page.evaluate("__filterReply='cancelled'")
        toggle.click()
        expect(status).to_contain_text("cancelled")
        expect(toggle).not_to_be_checked()
        cases.append("cancelled native confirmation/UAC retains previous preference")
        page.evaluate("__filterReply='normal'")
        toggle.click()
        expect(toggle).to_be_checked()
        expect(status).to_contain_text("restart EwP")
        refresh.click()
        expect(status).to_contain_text("restart EwP")
        cases.append("configured preference and restart notice survive refresh")
        page.locator("#gui-locale").select_option("pl")
        expect(status).to_contain_text("uruchom EwP ponownie")
        page.locator("#gui-theme").select_option("dark")
        page.locator("#native-network-filter").screenshot(path=args.output / "filter-pl-dark.png")
        page.locator("#gui-locale").select_option("en")
        page.locator("#gui-theme").select_option("light")
        toggle.click()
        expect(toggle).not_to_be_checked()
        expect(status).to_contain_text("Filter disabled")
        cases.append("EN/PL, dark/light and successful disable")
        verify = page.locator("#native-network-filter-verify")
        page.evaluate("__filterMode='policy-check-required';__filterRestart=false")
        refresh.click()
        expect(toggle).to_be_checked()
        assert not toggle.evaluate("e=>e.indeterminate")
        expect(status).to_have_text(
            "Filter is enabled in settings. Verification requires administrator permission."
        )
        expect(verify).to_be_visible()
        expect(recovery).to_be_hidden()
        count = page.evaluate("__nativeMessages.filter(m=>m.type==='network-filter-change').length")
        page.evaluate("__filterReply='cancelled'")
        verify.click()
        expect(status).to_contain_text("cancelled")
        expect(toggle).to_be_checked()
        expect(verify).to_be_visible()
        page.evaluate("__filterReply='normal'")
        verify.click()
        expect(status).to_have_text("Filter is enabled.")
        expect(verify).to_be_hidden()
        assert count == page.evaluate(
            "__nativeMessages.filter(m=>m.type==='network-filter-change').length"
        )
        refresh.click()
        expect(verify).to_be_visible()
        expect(status).to_have_text(
            "Filter is enabled in settings. Verification requires administrator permission."
        )
        cases.append(
            "partial ordinary checks are distinct; "
            "explicit verification/cancel never changes preference; "
            "refresh does not reuse cached full success"
        )
        page.locator("#gui-locale").select_option("pl")
        expect(status).to_have_text(
            "Filtr jest włączony w ustawieniach. Weryfikacja wymaga uprawnień administratora."
        )
        verify.click()
        expect(status).to_have_text("Filtr jest włączony.")
        page.locator("#gui-locale").select_option("en")
        page.evaluate("__filterRestart=true")
        refresh.click()
        expect(status).to_contain_text("restart EwP")
        toggle.click()
        expect(toggle).not_to_be_checked()
        cases.append("partial status preserves restart notice and live disable")
        page.evaluate("__filterReply='unavailable'")
        toggle.click()
        expect(status).to_contain_text("could not be confirmed")
        assert toggle.evaluate("e=>e.indeterminate")
        expect(recovery).to_be_visible()
        page.evaluate("__filterReply='normal'")
        recovery.click()
        expect(status).to_contain_text("Filter disabled")
        assert (
            page.evaluate(
                "__nativeMessages.filter(m=>m.type==='network-filter-change').at(-1).enabled"
            )
            is False
        )
        expect(recovery).to_be_hidden()
        cases.append("unknown status exposes explicit disable, never false enabled")
        page.evaluate("__filterReply='malformed'")
        toggle.click()
        expect(status).to_contain_text("did not return a confirmed result")
        expect(recovery).to_be_visible()
        page.evaluate("__filterReply='normal'")
        recovery.click()
        expect(status).to_contain_text("Filter disabled")
        cases.append("inconsistent native result is rejected")
        page.evaluate("__filterReply='hold'")
        toggle.click()
        page.wait_for_function("()=>__heldFilter!==null")
        expect(toggle).to_be_disabled()
        expect(refresh).to_be_disabled()
        page.evaluate("__filterReply='normal';__sendFilter(__heldFilter);__heldFilter=null")
        expect(toggle).to_be_enabled()
        expect(toggle).to_be_checked()
        cases.append("busy operation disables controls until confirmed result")
        page.locator("#check-telemetry").click()
        expect(page.locator("#telemetry-status")).to_contain_text("WebView2")
        page.evaluate(
            "__nativeReceive({data:{type:'prepare-close',id:'native-filter-test-close'}})"
        )
        page.wait_for_function(
            "()=>__nativeMessages.some(m=>m.type==='lifecycle-result'&&m.id==='native-filter-test-close')"
        )
        assert page.evaluate("__nativeMessages.find(m=>m.id==='native-filter-test-close').ok")
        cases.append("shared native dispatcher preserves telemetry and durable save-close")
        assert not errors and not external, (errors, external)
        native.close()
        browser.close()
    result = {
        "result": "PASS",
        "cases": cases,
        "page_errors": errors,
        "external_requests": external,
        "native_execution": False,
        "firewall_mutations": False,
        "provider_calls": False,
    }
    (args.output / "native-filter-browser.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
