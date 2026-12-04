"""Measure actual zoom-control geometry against a disposable local GUI, without media/models."""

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
        assert not errors and not external, (errors, external)
        browser.close()
    (args.output / "zoom-geometry.json").write_text(
        json.dumps(
            {
                "result": "PASS",
                "scope": "Chromium app CSS zoom; native ZoomFactor checked separately on Windows",
                "cases": results,
                "errors": errors,
                "external_requests": external,
            },
            indent=2,
        )
        + "\n"
    )
    print("PASS: constant visible controls25/100/200/500%, full/half viewport and pointer reset")


if __name__ == "__main__":
    main()
