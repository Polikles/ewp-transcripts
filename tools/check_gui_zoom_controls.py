"""Measure actual zoom-control geometry against a disposable local GUI, without media/models."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def check_stage_layout(page, reset):
    """Check the space left for controls after the app applies CSS zoom."""
    cases = 0
    for locale in ("pl", "en"):
        page.locator("#gui-locale").select_option(locale)
        for theme in ("light", "dark"):
            page.locator("#gui-theme").select_option(theme)
            assert page.locator("html").get_attribute("data-theme") == theme
            assert page.locator("html").get_attribute("lang") == locale
            for width in (1920, 960):
                page.set_viewport_size({"width": width, "height": 1080})
                for zoom in (100, 200):
                    if zoom == 200:
                        for _ in range(10):
                            page.keyboard.press("Control+=")
                    assert reset.inner_text() == f"{zoom}%"
                    for stage in page.evaluate("guiStages.map(([id])=>id)"):
                        page.evaluate("id=>showGuiStage(id)", stage)
                        issues = page.evaluate("""async()=>{
                            await document.fonts.ready;
                            const issues=[];
                            const pause=document.querySelector('#pause-transcriptions');
                            pause.hidden=false;
                            const selector='main button, #gui-sidebar button';
                            const visible=[...document.querySelectorAll(selector)]
                              .filter(el=>el.checkVisibility({visibilityProperty:true}) &&
                                  !el.closest('details:not([open])'))
                              .map(el=>[el,el.getBoundingClientRect()])
                              .filter(([,b])=>b.width && b.height);
                            for (const [i,[btn,a]] of visible.entries()) {
                              for(const [other,b] of visible.slice(i+1)){
                                if(btn.closest("section")!==other.closest("section")) continue;
                                if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 &&
                                   Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)
                                  issues.push(["overlap",btn.id||btn.innerText,other.id||other.innerText]);
                              }
                            }
                            const project=document.querySelector('#gui-project-selector strong');
                            if(getComputedStyle(project).fontWeight!=="400")
                              issues.push("project weight");
                            if(document.documentElement.scrollWidth>innerWidth+1)
                              issues.push("page overflow");
                            for(const el of document.querySelectorAll('#gui-stage-nav button'))
                              if(el.scrollWidth>el.clientWidth+1) issues.push("nav overflow");
                            const rows='.actions,.stage-queue-controls,.review-control-line,'+
                              '.credential-store-secondary,.provider-connection-check,'+
                              '#transcription-queue-actions';
                            for(const row of document.querySelectorAll(rows)){
                              let prev=null;
                              for(let el of row.children){
                                if(el.matches('.feedback-anchor'))
                                  el=el.querySelector('button')||el;
                                if(!el.matches('button,select,.connection-light')) continue;
                                const box=el.getBoundingClientRect();
                                if(!box.width||!box.height) continue;
                                if(prev && prev.right<=box.left && box.top<prev.bottom &&
                                   box.bottom>prev.top &&
                                   Math.abs(box.top+box.bottom-prev.top-prev.bottom)>4)
                                  issues.push([row.className,el.id]);
                                prev=box;
                              }
                            }
                            return issues;
                        }""")
                        assert not issues, (locale, theme, width, zoom, stage, issues)
                        cases += 1
                reset.click()
    return cases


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
        page = browser.new_page()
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
        reset = page.locator("#interface-zoom-reset")
        for width, height in [(1280, 900), (640, 720)]:
            page.set_viewport_size({"width": width, "height": height})
            reset.click()
            baseline = page.locator("#interface-zoom").bounding_box()
            assert baseline
            for target, keys in [(200, 10), (500, 30), (25, -48)]:
                for _ in range(abs(keys)):
                    page.keyboard.press("Control+=" if keys > 0 else "Control+-")
                assert reset.inner_text() == f"{target}%"
                actual = page.locator("#interface-zoom").bounding_box()
                assert actual
                assert all(abs(actual[k] - baseline[k]) < 2 for k in ["width", "height"]), (
                    target,
                    baseline,
                    actual,
                )
                assert 0 <= actual["x"] < width and actual["x"] + actual["width"] <= width
                assert 0 <= actual["y"] < height and actual["y"] + actual["height"] <= height
                results.append(
                    {
                        "viewport": [width, height],
                        "zoom": target,
                        "width": actual["width"],
                        "height": actual["height"],
                        "in_viewport": True,
                    }
                )
                page.locator("#interface-zoom").screenshot(
                    path=str(args.output / f"control-{width}-{target}.png")
                )
            reset.click()
            assert reset.inner_text() == "100%"
            assert page.evaluate("getComputedStyle(document.documentElement).zoom") == "1"
        layout_cases = check_stage_layout(page, reset)
        assert not errors and not external, (errors, external)
        browser.close()
    (args.output / "zoom-geometry.json").write_text(
        json.dumps(
            {
                "result": "PASS",
                "scope": "Chromium app CSS zoom; native ZoomFactor checked separately on Windows",
                "cases": results,
                "stage_layout_cases": layout_cases,
                "errors": errors,
                "external_requests": external,
            },
            indent=2,
        )
        + "\n"
    )
    print("PASS: constant visible controls25/100/200/500%, full/half viewport and pointer reset")
    print(f"PASS: {layout_cases} stage layouts at 100/200% in EN/PL and light/dark themes")


if __name__ == "__main__":
    main()
