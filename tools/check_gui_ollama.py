"""Explicit synthetic-loopback browser checks; no LLM inference or user media."""

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--model", default="synthetic:local")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert urlsplit(args.url).hostname == urlsplit(args.endpoint).hostname == "127.0.0.1"
    assert args.model == "synthetic:local", "Use the owned synthetic fixture, not a user's server"
    args.output.mkdir(parents=True, exist_ok=True)
    errors, external, requests, cases = [], [], [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: requests.append(r.url))
        page.route(
            "**/*",
            lambda r: (
                r.continue_()
                if urlsplit(r.request.url).hostname == "127.0.0.1"
                else (external.append(r.request.url), r.abort())
            ),
        )
        page.route(
            re.compile(r"/api/v1/(ollama/models|local-models)$"),
            lambda r: r.fulfill(
                json={
                    "provider": r.request.post_data_json.get("provider", "ollama"),
                    "models": [{"id": "zeta"}, {"id": args.model}, {"id": "alpha"}],
                }
            ),
        )
        launch_requests = []

        def launch_response(route):
            launch_requests.append(route.request.post_data_json)
            route.fulfill(json={"status": "started"})

        page.route("**/api/v1/ollama/start", launch_response)
        page.goto(args.url)
        page.wait_for_function("()=>automaticRecoveryReady&&!workspaceRestoreBusy")
        page.evaluate("()=>{clearInterval(guiQueuePollingTimer);guiQueuePollingTimer=null;}")
        assert not any("/ollama/models" in url for url in requests)
        for locale, theme in [("en", "light"), ("pl", "dark")]:
            page.evaluate(
                """s=>{for(const [id,value] of [['gui-locale',s[0]],['gui-theme',s[1]]]){
              const e=document.getElementById(id);e.value=value;
              e.dispatchEvent(new Event('change'));}}""",
                [locale, theme],
            )
            for width in [1920, 960]:
                page.set_viewport_size({"width": width, "height": 1080})
                for prefix in ["correction", "translation"]:
                    stage = "correction" if prefix == "correction" else "translation"
                    page.evaluate(
                        """s=>{showGuiStage(s);const d=s==='correction'
                        ?correctionProviderSettings:translationProviderSettings;d.open=true;}""",
                        stage,
                    )
                    before = sum("/ollama/models" in url for url in requests)
                    page.locator(f"#{prefix}-provider").select_option("ollama")
                    assert (
                        page.locator(f"#{prefix}-endpoint").input_value()
                        == "http://127.0.0.1:11434"
                    )
                    assert page.locator(f"#{prefix}-ollama-model-controls").is_visible()
                    assert (
                        page.locator(f"#{prefix}-ollama-model-controls a").get_attribute("href")
                        == f"/help/ollama?lang={locale}"
                    )
                    assert page.locator(f"#{prefix}-check-provider").is_visible()
                    page.wait_for_function(
                        "p=>document.getElementById(p+'-model').value==='alpha'", arg=prefix
                    )
                    assert before + 1 == sum("/ollama/models" in url for url in requests)
                    before_launch = len(launch_requests)
                    start = page.locator(f"#{prefix}-ollama-start")
                    assert start.is_visible()
                    assert start.inner_text() == (
                        "Uruchom Ollama" if locale == "pl" else "Start Ollama"
                    )
                    start.click()
                    page.wait_for_function(
                        "p=>!document.getElementById(p+'-ollama-start').disabled", arg=prefix
                    )
                    assert len(launch_requests) == before_launch + 1
                    assert launch_requests[-1] == {"endpoint": "http://127.0.0.1:11434"}
                    assert page.locator(f"#{prefix}-ollama-models").input_value() == "alpha"
                    disclosure = page.locator(f"#{prefix}-workflow [name=confirmed]").locator("..")
                    if locale == "pl":
                        page.wait_for_function(
                            "p=>document.querySelector('#'+p+'-workflow [name=confirmed]')"
                            ".closest('label').textContent.includes('serwera Ollama')",
                            arg=prefix,
                        )
                        assert "I understand" not in disclosure.inner_text()
                    page.locator(f"#{prefix}-model").fill(args.model)
                    page.locator(f"#{prefix}-endpoint").fill(args.endpoint)
                    page.locator(f"#{prefix}-ollama-refresh").click()
                    page.wait_for_function(
                        "p=>document.getElementById(p+'-ollama-models').options.length===4",
                        arg=prefix,
                    )
                    page.locator(f"#{prefix}-ollama-models").select_option(args.model)
                    assert page.locator(f"#{prefix}-model").input_value() == args.model
                    page.locator(f"#{prefix}-check-provider").click()
                    page.wait_for_function(
                        "p=>(p==='correction'?providerCheckLight:translationCheckLight).classList.contains('connection-ok')",
                        arg=prefix,
                    )
                    # Model/endpoint choices require fresh confirmation; no generation follows.
                    page.evaluate(
                        "p=>{const f=document.querySelector('#'+p+'-workflow');"
                        "f.querySelector('[name=confirmed]').checked=true;}",
                        prefix,
                    )
                    page.locator(f"#{prefix}-model").fill(args.model)
                    assert not page.locator(f"#{prefix}-workflow [name=confirmed]").is_checked()
                    # Saved dictionaries/profile JSON may put the provider after dependent fields.
                    page.evaluate(
                        """async a=>{await applyWorkspaceFields({
                      [a.p+'-model']:a.model,[a.p+'-endpoint']:a.endpoint,
                      [a.p+'-provider']:'ollama'});} """,
                        {"p": prefix, "model": args.model, "endpoint": args.endpoint},
                    )
                    assert page.locator(f"#{prefix}-endpoint").input_value() == args.endpoint
                    assert page.locator(f"#{prefix}-model").input_value() == args.model
                    assert not page.locator(f"#{prefix}-workflow [name=confirmed]").is_checked()
                    label = "Odśwież listę modeli" if locale == "pl" else "Refresh model list"
                    page.locator(f"#{prefix}-ollama-models").focus()
                    # Focusing can scroll the page between two protocol calls.
                    # Compare both rectangles in the same rendering frame.
                    spacing = page.evaluate(
                        "p=>{const s=document.getElementById(p+'-ollama-models')"
                        ".getBoundingClientRect();"
                        "const b=document.getElementById(p+'-ollama-refresh')"
                        ".getBoundingClientRect();"
                        "return b.top-s.bottom;}",
                        prefix,
                    )
                    assert spacing >= 6, (prefix, locale, width, spacing)
                    row = page.evaluate(
                        "p=>{const a=document.getElementById(p+'-ollama-refresh')"
                        ".getBoundingClientRect();"
                        "const b=document.getElementById(p+'-ollama-start')"
                        ".getBoundingClientRect();"
                        "return {sameLine:Math.abs(a.top-b.top)<2,separate:b.left>=a.right+6};}",
                        prefix,
                    )
                    assert row["sameLine"] and row["separate"], (prefix, locale, width, row)
                    page.wait_for_function(
                        "a=>document.getElementById(a.p+'-ollama-refresh').textContent===a.label",
                        arg={"p": prefix, "label": label},
                    )
                    page.screenshot(path=str(args.output / f"{prefix}-{locale}-{width}.png"))
                    cases.append(
                        {
                            "provider": prefix,
                            "locale": locale,
                            "theme": theme,
                            "width": width,
                            "automatic_catalog_first_model_and_spacing": "PASS",
                            "metadata_list_and_readiness": "PASS",
                            "localized_disclosure": "PASS",
                            "provider_first_restore": "PASS",
                            "fresh_consent": "PASS",
                        }
                    )
        # A server-provided ID must remain data, including a string equal to a translated label.
        route_pattern = "**/api/v1/ollama/models"
        page.route(
            route_pattern,
            lambda r: r.fulfill(
                json={
                    "provider": "ollama",
                    "models": [{"id": "Provider"}, {"id": "<img src=x onerror=alert(1)>"}],
                }
            ),
        )
        page.evaluate("()=>{showGuiStage('correction');correctionProviderSettings.open=true;}")
        page.locator("#correction-ollama-refresh").click()
        page.wait_for_function(
            "()=>document.querySelector('#correction-ollama-models').options.length===3"
        )
        assert page.locator("#correction-ollama-models option").all_text_contents()[1:] == [
            "<img src=x onerror=alert(1)>",
            "Provider",
        ]
        assert page.locator("#correction-ollama-model-controls img").count() == 0
        page.unroute(route_pattern)
        cases.append({"model_id_rendering": "PASS; literal, untranslated and inert"})
        # LM Studio uses the same automatic metadata-only picker.
        for prefix in ["correction", "translation"]:
            page.evaluate(
                "p=>{showGuiStage(p);(p==='correction'?correctionProviderSettings:translationProviderSettings).open=true;}",
                prefix,
            )
            page.locator(f"#{prefix}-provider").select_option("lm-studio")
            page.wait_for_function(
                "p=>document.getElementById(p+'-model').value==='alpha'", arg=prefix
            )
            assert (
                page.locator(f"#{prefix}-provider option:checked").inner_text()
                == "LM Studio (lokalny)"
            )
        cases.append({"lm_studio_automatic_catalog": "PASS; both forms, local label"})
        page.evaluate("()=>{showGuiStage('correction');correctionProviderSettings.open=true;}")
        # Check both old provider choices still have their original defaults and key visibility.
        for selected, endpoint in [
            ("lm-studio", "http://127.0.0.1:1234/v1"),
            ("openrouter", "https://openrouter.ai/api/v1"),
        ]:
            page.locator("#correction-provider").select_option(selected)
            assert page.locator("#correction-endpoint").input_value() == endpoint
            assert page.locator("#correction-ollama-model-controls").is_visible() == (
                selected == "lm-studio"
            )
        cases.append({"existing_provider_defaults": "PASS"})
        # Save both local choices through real workspace IO, reload, and require no auto lookup.
        fields = {
            f"{p}-{key}": value
            for p in ["correction", "translation"]
            for key, value in [
                ("model", args.model),
                ("endpoint", args.endpoint),
                ("provider", "ollama"),
            ]
        }
        page.evaluate("async f=>{await applyWorkspaceFields(f)}", fields)
        page.wait_for_function("()=>!!activeWorkspaceId&&!workspaceAutosaveBusy")
        page.evaluate(
            "()=>{workspaceList.value=activeWorkspaceKey;workspaceName.value=activeWorkspaceName;}"
        )
        with page.expect_response("**/api/v1/workspaces/save") as saved:
            page.evaluate("()=>document.querySelector('#save-workspace').click()")
        assert saved.value.status == 200
        page.wait_for_function("()=>!workspaceExplicitSaveBusy")
        before = sum("/ollama/models" in url for url in requests)
        page.reload()
        page.wait_for_function("()=>automaticRecoveryReady&&!workspaceRestoreBusy")
        for prefix in ["correction", "translation"]:
            assert page.locator(f"#{prefix}-provider").input_value() == "ollama"
            assert page.locator(f"#{prefix}-model").input_value() == args.model
            assert page.locator(f"#{prefix}-endpoint").input_value() == args.endpoint
            assert not page.locator(f"#{prefix}-workflow [name=confirmed]").is_checked()
        assert before == sum("/ollama/models" in url for url in requests)
        assert not any("/generate" in url for url in requests)
        cases.append(
            {
                "actual_save_reload": (
                    "PASS; provider/model/address retained; no auto lookup/generation or consent"
                )
            }
        )
        # A restored model is discovered when the user opens provider settings.
        for prefix in ["correction", "translation"]:
            page.evaluate(
                "p=>{showGuiStage(p);(p==='correction'?correctionProviderSettings:translationProviderSettings).open=false;}",
                prefix,
            )
            page.wait_for_timeout(50)
            before = sum("/ollama/models" in url for url in requests)
            page.evaluate(
                """p=>{document.querySelector('#'+p+'-workflow [name=confirmed]').checked=true;
                (p==='correction'?correctionProviderSettings:translationProviderSettings).open=true;}""",
                prefix,
            )
            page.wait_for_function(
                "p=>document.getElementById(p+'-ollama-models').value==='synthetic:local'",
                arg=prefix,
            )
            assert page.locator(f"#{prefix}-model").input_value() == args.model
            assert page.locator(f"#{prefix}-workflow [name=confirmed]").is_checked()
            assert before + 1 == sum("/ollama/models" in url for url in requests)
            cases.append(
                {"restored_provider_settings": prefix, "list_and_selection_and_consent": "PASS"}
            )
        # Synthetic submit responses exercise only the real form/labels/one-shot flag.
        generated = []

        def generation_response(route):
            fresh = route.request.post_data_json.get("fresh_generation") is True
            generated.append(fresh)
            route.fulfill(
                json={
                    "candidate_path": "/synthetic/revision.json",
                    "result_path": "/synthetic/results.json",
                    "job_id": "synthetic",
                    "revision_number": 1,
                    "provider": "ollama",
                    "model": args.model,
                    "endpoint_kind": "local",
                    "dictionary": None,
                    "final": False,
                    "warnings": [],
                    "statistics": {
                        "source_tokens": 1,
                        "revision_tokens": 1,
                        "unchanged": 1,
                        "substitutions": 0,
                    },
                    "execution": {
                        "new_api_responses": 1 if fresh else 0,
                        "saved_responses_only": not fresh,
                        "fresh_generation": fresh,
                    },
                }
            )

        page.route("**/api/v1/corrections/generate", generation_response)
        page.evaluate("""()=>{showGuiStage('correction');
            correctionForm.elements.namedItem('result_path').value='/synthetic/results.json';
            correctionForm.elements.namedItem('confirmed').checked=true;
            document.getElementById('generate-correction').disabled=false;}""")
        page.locator("#generate-correction").click()
        page.wait_for_function(
            "()=>document.getElementById('correction-status').textContent"
            ".includes('Użyto zapisanych odpowiedzi')"
        )
        assert generated == [False]
        fresh_box = page.locator("#correction-workflow [name=fresh_generation]")
        assert "nową próbę" in fresh_box.locator("..").inner_text()
        fresh_box.check()
        page.evaluate("()=>document.getElementById('generate-correction').disabled=false")
        page.locator("#generate-correction").click()
        page.wait_for_function(
            "()=>document.getElementById('correction-status').textContent"
            ".includes('Model zwrócił tekst bez zmian')"
        )
        assert generated == [False, True]
        assert not fresh_box.is_checked()
        assert "fresh_generation" not in page.evaluate(
            "()=>JSON.stringify(collectWorkspaceFields())"
        )
        page.screenshot(path=str(args.output / "correction-cache-fresh-pl.png"))
        cases.append({"cached_and_fresh_form": "PASS; PL statuses and transient fresh flag"})
        # Real batch handler: continue after a safe failure and retain both results.
        batch_requests = []
        page.unroute("**/api/v1/corrections/generate")

        def batch_response(route):
            batch_requests.append(route.request.post_data_json)
            if len(batch_requests) == 1:
                route.fulfill(
                    status=400,
                    json={
                        "error": {
                            "code": "CORRECTION_PROVIDER_PERMANENT",
                            "message": (
                                "OLLAMA_RESPONSE_TRUNCATED: Ollama did not complete the response."
                            ),
                        }
                    },
                )
            else:
                generation_response(route)

        page.route("**/api/v1/corrections/generate", batch_response)
        page.evaluate("""()=>{
            refreshJobs=async()=>{document.getElementById('correction-result').textContent='';};
            reportWorkflowError=async()=>{};reportWorkflowSuccess=async()=>{};
            stageQueueJobs=['first','second'].map(id=>({job_id:id,status:'completed',result_path:'/synthetic/'+id+'_results.json',output_directory:'/synthetic',workflow:{correction:{state:'pending'}}}));
            stageQueueSelections.correction=new Set(['first','second']);
            correctionForm.elements.namedItem('confirmed').checked=true;
            correctionForm.elements.namedItem('fresh_generation').checked=true;
            document.getElementById('generate-correction').disabled=false;
            correctionForm.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));
        }""")
        page.wait_for_function(
            "()=>document.getElementById('correction-status').textContent"
            ".includes('propozycje 1, błędy 1')"
        )
        diagnostics = json.loads(page.locator("#correction-result").text_content())
        assert len(batch_requests) == 2 and all(r["fresh_generation"] for r in batch_requests)
        assert len(diagnostics) == 2
        assert diagnostics[0]["status"] == "failed"
        assert "OLLAMA_RESPONSE_TRUNCATED" in diagnostics[0]["error"]["message"]
        assert diagnostics[1]["result"]["execution"]["new_api_responses"] == 1
        assert not fresh_box.is_checked()
        cases.append({"batch_fresh_failure_and_success_diagnostics": "PASS"})
        browser.close()
    report = {
        "result": "PASS" if not errors and not external else "FAIL",
        "cases": cases,
        "javascript_errors": errors,
        "external_page_requests": external,
        "scope": (
            "Synthetic model metadata/readiness/UI/save-reload only; "
            "no real inference or whole-process egress qualification."
        ),
    }
    (args.output / "browser-evidence.json").write_text(json.dumps(report, indent=2) + "\n")
    assert report["result"] == "PASS", report
    print(f"PASS: {len(cases)} browser scenarios; zero JavaScript errors/external page requests")


if __name__ == "__main__":
    main()
