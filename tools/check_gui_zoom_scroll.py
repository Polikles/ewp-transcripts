"""Actual scroll geometry at the zoom boundary on a disposable GUI; no ASR or user files."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert urlsplit(args.url).hostname == "127.0.0.1"
    args.output.mkdir(parents=True, exist_ok=True)
    results, errors, external = [], [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for mode in ["browser", "modelled-host"]:
            context = browser.new_context()
            if mode == "modelled-host":
                context.add_init_script("""window.chrome=window.chrome||{};
                  window.testHostZoom=1;
                  window.testSetZoom=f=>{window.testHostZoom=f;
                    document.documentElement.style.zoom=String(f);
                    window.testReceive({data:{type:'zoom-state',factor:f}})};
                  window.chrome.webview={addEventListener:(name,fn)=>window.testReceive=fn,
                    postMessage:m=>{if(m.type==='zoom'||m.type==='zoom-query')
                      setTimeout(()=>window.testSetZoom(m.factor||window.testHostZoom),0)}};""")
            page = context.new_page()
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
            page.wait_for_function("()=>automaticRecoveryReady&&!workspaceRestoreBusy")
            page.evaluate("""()=>{clearInterval(guiQueuePollingTimer);guiQueuePollingTimer=null;
              guiKnownJobs=Array.from({length:4},(_,i)=>({job_id:'scroll-fixture-'+i,
                planned_job_id:'Synthetic episode '+i,input_path:'synthetic-'+i+'.wav',
                status:'failed',result_path:'',workflow:{}}));
              guiActiveJobId='scroll-fixture-0';showGuiStage('workspace');updateGuiContext();}""")
            assert page.locator("#gui-recordings .gui-recording").count() == 4
            for width, height in [(1920, 1080), (960, 1080)]:
                page.set_viewport_size({"width": width, "height": height})
                targets = (
                    [174, 175, 200, 500, 174]
                    if mode == "modelled-host"
                    else [170, 180, 200, 500, 170]
                )
                for target in targets:
                    if mode == "modelled-host":
                        page.evaluate("f=>window.testSetZoom(f)", target / 100)
                    else:
                        page.locator("#interface-zoom-reset").click()
                        for _ in range((target - 100) // 10):
                            page.keyboard.press("Control+=")
                    page.wait_for_function(
                        "v=>document.querySelector('#interface-zoom-reset').textContent===v+'%'",
                        arg=target,
                    )
                    flow = target >= 175
                    assert (
                        page.evaluate("document.documentElement.hasAttribute('data-gui-zoom-flow')")
                        == flow
                    )
                    if not flow:
                        assert page.evaluate(
                            "['gui-active-context','gui-stage-nav'].every(id=>getComputedStyle(document.getElementById(id)).position==='sticky')"
                        )
                    else:
                        page.evaluate("""()=>{window.scrollTo({top:0,behavior:'instant'});
                          window.testPanels=['gui-sidebar','gui-active-context','gui-stage-nav','gui-task-context']
                            .map(id=>document.getElementById(id)).filter(e=>e.getClientRects().length);
                          window.testBefore=testPanels.map(e=>e.getBoundingClientRect().top);
                          const end=Math.max(...testPanels.map(e=>e.getBoundingClientRect().bottom))
                          window.scrollTo({top:end+100,behavior:'instant'});} """)
                        page.wait_for_timeout(150)
                        assert page.evaluate(
                            "testPanels.length>=3&&window.scrollY>100&&testPanels.every((e,i)=>getComputedStyle(e).position==='static'&&e.getBoundingClientRect().bottom<0&&Math.abs(e.getBoundingClientRect().top-testBefore[i]+window.scrollY)<2)"
                        )
                        assert page.locator("#interface-zoom").is_visible()
                        page.screenshot(
                            path=str(args.output / f"{mode}-{width}-{target}-scrolled.png")
                        )
                    results.append(
                        {
                            "mode": mode,
                            "viewport": [width, height],
                            "zoom": target,
                            "flow": flow,
                            "result": "PASS",
                        }
                    )
                page.locator("#interface-zoom-reset").click()
                page.wait_for_function(
                    "()=>document.querySelector('#interface-zoom-reset').textContent==='100%'"
                    "&&!document.documentElement.hasAttribute('data-gui-zoom-flow')"
                )
            assert page.locator("#gui-recordings .gui-recording").count() == 4
            context.close()
        browser.close()
    assert not errors and not external, (errors, external)
    (args.output / "scroll-geometry.json").write_text(
        json.dumps(
            {
                "result": "PASS",
                "scope": "Browser keyboard/modelled host175%; Windows checked separately",
                "cases": results,
                "errors": errors,
                "external_requests": external,
                "synthetic_recordings": 4,
            },
            indent=2,
        )
        + "\n"
    )
    print(
        "PASS: real scrolling/full-half viewport/below-boundary restore; four synthetic recordings"
    )


if __name__ == "__main__":
    main()
