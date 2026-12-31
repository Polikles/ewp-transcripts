"""Synthetic grouped-plan recovery across a real service restart; no models/provider calls."""

from __future__ import annotations

import argparse
import json
import wave
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument(
        "--phase",
        choices=[
            "save",
            "restore",
            "variations",
            "race",
            "tracks",
            "editors",
            "rejection",
            "drop",
            "projects",
            "options",
            "options_restore",
        ],
        required=True,
    )
    parser.add_argument("--confirm-disposable-service", action="store_true", required=True)
    args = parser.parse_args()
    assert urlsplit(args.url).hostname in {"127.0.0.1", "localhost"}
    args.root.mkdir(parents=True, exist_ok=True)
    errors, external, operations = [], [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context()
        context.add_init_script("""window.chrome=window.chrome||{};window.testReplies=[];
          window.chrome.webview={addEventListener:(name,fn)=>window.testReceive=fn,
          postMessage:value=>window.testReplies.push(value)};""")
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on(
            "request",
            lambda request: (
                operations.append(urlsplit(request.url).path) if request.method == "POST" else None
            ),
        )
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
                "()=>automaticRecoveryReady&&!workspaceRestoreBusy&&!workspaceAutosaveBusy&&!userProfileBusy&&!guiMediaImportBusy&&!guiBatchBusy"
            )

        def close_ready(tag):
            page.evaluate("tag=>window.testReceive({data:{type:'prepare-close',id:tag}})", tag)
            page.wait_for_function("tag=>window.testReplies.some(r=>r.id===tag)", arg=tag)
            reply = page.evaluate("tag=>window.testReplies.find(r=>r.id===tag)", tag)
            assert reply["ok"] and not reply["dirty"], reply

        ready()
        if args.phase == "editors":
            result = args.root / "sample_results.json"
            example = Path(__file__).resolve().parents[1] / "examples/results.example.json"
            result.write_bytes(example.read_bytes())
            page.evaluate(
                "([result,root])=>openManualReviewForResult(result,root)",
                [str(result), str(args.root)],
            )
            assert page.evaluate("!!reviewDocument"), page.locator("#review-status").inner_text()
            source = page.locator("#review-editor textarea").first
            intermediate = args.root / "state" / "intermediate"
            assert Path(page.evaluate("reviewDocument.review_path")).is_relative_to(intermediate)
            assert source.evaluate("node=>!node.spellcheck")
            for locale, theme in (("pl", "dark"), ("pl", "light"), ("en", "dark"), ("en", "light")):
                page.locator("#gui-locale").select_option(locale)
                page.locator("#gui-theme").select_option(theme)
                source.focus()
                gap = source.evaluate("""async el=>{
                  await document.fonts.ready;
                  const range=document.createRange();
                  range.selectNodeContents(el.closest('label'));
                  range.setEndBefore(el);
                  const label=range.getBoundingClientRect();
                  const style=getComputedStyle(el);
                  if(!label.width || !el.matches(':focus-visible')) return null;
                  return el.getBoundingClientRect().top - label.bottom
                    - parseFloat(style.outlineOffset) - parseFloat(style.outlineWidth);
                }""")
                assert gap is not None and gap > 0, (locale, theme, gap)
            source.focus()
            source.press("End")
            source.press("Space")
            page.wait_for_function("()=>!reviewDirty && !workspaceAutosaveBusy")
            assert source.evaluate("el=>el===document.activeElement && el.value.endsWith(' ')")
            assert page.evaluate(
                """([result,root])=>openEnhancedTranslationReview({
                    result_path:result, output_root:root, target_language:'pl'
                })""",
                [str(result), str(args.root)],
            ), page.locator("#translation-review-status").inner_text()
            target = page.locator("#translation-review-editor textarea").first
            assert Path(page.evaluate("translationReview.review_path")).is_relative_to(intermediate)
            assert page.evaluate("currentTranslationReviewCandidate().output_root") == str(
                args.root
            )
            assert target.evaluate("node=>!node.spellcheck")
            speaker = page.locator(".translation-source-label [data-gui-content]").first
            assert speaker.text_content() == " (jan)", speaker.text_content()
            assert page.evaluate("""()=>{
              const groups=[providerCheckGroup, translationCheckGroup];
              return groups.every(group=>{
                const host=document.createElement('div');
                host.className='actions';
                host.style.width='185px';
                const clone=group.cloneNode(true);
                host.append(clone);
                document.body.append(host);
                const centered=['unknown','ok','error'].every(state=>{
                  const light=clone.querySelector('.connection-light');
                  light.className='connection-light connection-'+state;
                  const a=clone.querySelector('button').getBoundingClientRect();
                  const b=light.getBoundingClientRect();
                  return b.width>0 && Math.abs(a.top+a.height/2-b.top-b.height/2)<1;
                });
                host.remove();
                return centered;
              });
            }""")
            target.fill("A")
            page.wait_for_function("()=>!translationReviewDirty && !workspaceAutosaveBusy")
            assert target.evaluate("el=>el===document.activeElement && el.selectionStart===1")
            page.evaluate("""()=>{
                const post=queuePost;
                queuePost=async (path,...args)=>{
                  const reply=await post(path,...args);
                  if (path.endsWith('/translation-reviews/save') && !window.releaseDraft) {
                    await new Promise(resolve=>window.releaseDraft=resolve);
                  }
                  return reply;
                };
            }""")
            target.press("b")
            page.wait_for_function("()=>typeof window.releaseDraft==='function'")
            target.press("c")
            target.evaluate("el=>el.setSelectionRange(1,3)")
            page.evaluate("()=>window.releaseDraft()")
            page.wait_for_function("()=>!translationReviewDirty && !workspaceAutosaveBusy")
            assert target.evaluate("""el=>el===document.activeElement && el.value==='Abc'
                && el.selectionStart===1 && el.selectionEnd===3""")
            assert page.evaluate("translationReviewHistory.length>=4")
            close_ready("autosave-while-typing")
            assert page.evaluate("""async()=>{
                const saved=await queuePost('/api/v1/translation-reviews/load',
                    translationReviewContext());
                return saved.units[0].target_text==='Abc';
            }""")
            page.evaluate("""()=>{
              workspaceAutosave.checked=false;
              showGuiStage('review');
              window.longFixture=structuredClone(reviewDocument);
              longFixture.anchors[0].blocks=Array.from({length:24},()=>({
                speaker_id:longFixture.speakers[0],text:'one two three four'
              }));
            }""")
            for button, focus in (
                ("review-cursor-split", "textarea"),
                ("review-isolate", "select"),
            ):
                page.evaluate("()=>renderReview(structuredClone(longFixture))")
                rows = page.locator("#review-editor .review-block")
                block = rows.nth(15)
                end = 7 if focus == "select" else 4
                block.locator("textarea").evaluate(
                    """(el,end)=>{
                        el.focus();el.setSelectionRange(4,end);
                        el.scrollIntoView({block:'center',behavior:'instant'});
                    }""",
                    end,
                )
                before = block.locator("textarea").bounding_box()["y"]
                block.locator("." + button).click()
                page.wait_for_function(
                    "()=>document.querySelectorAll('#review-editor .review-block').length>24"
                )
                page.evaluate(
                    "()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"
                )
                active = rows.nth(16).locator(focus)
                assert active.evaluate("node=>node===document.activeElement")
                assert abs(active.bounding_box()["y"] - before) < 50
                assert rows.nth(16).locator("textarea").input_value().startswith("two")
                assert rows.nth(16).locator("textarea").evaluate("node=>!node.spellcheck")
            page.evaluate("""()=>{
              const doc=structuredClone(longFixture);
              doc.anchors=[{...doc.anchors[0],last_word_id:'word_000004',
                blocks:[{speaker_id:'speaker_001',text:'Welcome to another episode.'}]},
                {...doc.anchors[0],first_word_id:'word_000005',
                blocks:[{speaker_id:'speaker_002',text:'Today we discuss transcription.'}]}];
              renderReview(doc);
              resetReviewHistory();
              reviewSectionIndex=1;updateReviewSections();
              window.confirm=()=>false;
            }""")
            merge = page.locator("#review-editor .review-merge")
            assert merge.first.is_disabled()
            assert merge.last.is_enabled()
            merge.last.click()
            assert merge.count() == 2
            page.evaluate("()=>{window.confirm=()=>true}")
            merge.last.click()
            page.wait_for_function("()=>reviewDocument.anchors.length===1")
            assert page.evaluate("reviewDocument.anchors[0].blocks[0].speaker_id") == "speaker_001"
            assert "episode. Today" in page.locator("#review-editor textarea").first.input_value()
            page.locator("#undo-review").click()
            assert merge.count() == 2
            page.locator("#redo-review").click()
            assert merge.count() == 1
        elif args.phase == "options":
            path = args.root / "Lecture.wav"
            with wave.open(str(path), "wb") as audio:
                audio.setparams((1, 2, 16000, 0, "NONE", ""))
                audio.writeframes(b"\x01\x00" * 16000)
            page.locator("#gui-locale").select_option("pl")
            page.locator("#workflow input[type=file]").set_input_files(path)
            ready()
            page.locator("[data-episode-speakers]").select_option("auto")
            page.locator("#workflow button[value=dry-run]").click()
            ready()
            page.locator("#workflow input[name=confirmed]").check()
            page.locator("#workflow button[value=transcriptions]").click()
            ready()
            row = page.locator("#transcription-jobs .queue-job-actions")
            change = row.locator(".edit-queue-options")
            assert change.inner_text() == "Ustawienia zadania"
            assert row.locator("button").nth(1).inner_text() == "Wstrzymaj zadanie"
            row.locator("button").nth(1).click()
            page.wait_for_function("()=>guiQueueJobs[0]?.status==='cancelled'")
            change.click()
            dialog = page.locator("#queue-job-options")
            assert dialog.locator("select[name=speaker_count]").input_value() == "auto"
            dialog.locator("select[name=speaker_count]").select_option("1")
            dialog.locator("select[name=language]").select_option("en")
            dialog.locator("button[type=submit]").click()
            page.wait_for_function("""()=>!document.querySelector('#queue-job-options') ||
                !document.querySelector('#queue-job-options button').disabled""")
            assert not dialog.count(), dialog.inner_text()
            assert page.evaluate("guiQueueJobs[0].status") == "cancelled"
            assert page.locator(".gui-job-status").first.inner_text() == "WSTRZYMANO"
            assert page.evaluate("guiQueueJobs[0].speaker_count") == 1
            assert page.evaluate("guiQueueJobs[0].language") == "en"
            row.locator("button").nth(1).click()
            page.wait_for_function("()=>guiQueueJobs[0]?.status==='staged'")
            change.click()
            assert dialog.locator("select[name=speaker_count]").input_value() == "1"
            dialog.locator("select[name=language]").select_option("pl")
            dialog.locator("button[type=submit]").click()
            dialog.wait_for(state="detached")
            assert page.evaluate("guiQueueJobs[0].language") == "pl"
            assert "/api/v1/transcriptions/start" not in operations
            close_ready("updated-options")
        elif args.phase == "options_restore":
            assert page.evaluate("guiQueueJobs.map(j=>[j.status,j.language,j.speaker_count])") == [
                ["staged", "pl", 1]
            ]
            assert "/api/v1/transcriptions/start" not in operations
        elif args.phase == "projects":
            menu = page.locator("#gui-project-selector")
            panel = page.locator("#gui-project-picker")

            def switched(name):
                page.wait_for_function("()=>!projectSwitchBusy")
                assert not panel.is_visible(), panel.locator("[role=status]").inner_text()
                assert menu.locator("strong").text_content() == name
                assert page.evaluate("workflowOutput.value") == str(args.root / name)
                ready()

            def create(name):
                menu.click()
                page.locator("#new-project").click()
                page.locator("#new-project-name").fill(name)
                page.locator("#new-project-output").fill(str(args.root / name))
                page.locator("#create-project button[type=submit]").click()
                switched(name)

            def switch(name):
                menu.click()
                page.locator("#saved-project-list button").filter(has_text=name).click()
                switched(name)

            create("Studio A")
            audio_option = page.locator("#retain-video-audio")
            assert audio_option.is_checked()
            audio_option.uncheck()
            path = args.root / "episode.wav"
            with wave.open(str(path), "wb") as audio:
                audio.setparams((1, 2, 16000, 0, "NONE", ""))
                audio.writeframes(b"\x01\x00" * 16000)
            page.locator("#workflow input[type=file]").set_input_files(path)
            ready()
            page.locator("#workflow button[value=dry-run]").click()
            ready()
            page.locator("#workflow input[name=confirmed]").check()
            page.locator("#workflow button[value=transcriptions]").click()
            ready()
            assert page.evaluate("guiQueueJobs.map(j=>j.status)") == ["staged"]
            planned = Path(page.evaluate("guiQueueJobs[0].planned_result_path"))
            assert planned.parent == args.root / "Studio A" / "asr", planned
            assert Path(page.evaluate("activeWorkspaceStorageDirectory")).name == "workstate"
            result = args.root / "sample_results.json"
            example = Path(__file__).resolve().parents[1] / "examples/results.example.json"
            result.write_bytes(example.read_bytes())
            page.evaluate(
                "([result,root])=>openManualReviewForResult(result,root)",
                [str(result), str(args.root / "Studio A")],
            )
            edited = "Welcome to a studio episode."
            page.locator("#review-editor textarea").first.fill(edited)
            create("Studio B")
            assert audio_option.is_checked()
            assert not page.evaluate("guiQueueJobs.length || selectedGuiAudio.length")
            assert not page.evaluate("reviewDocument || translationReview")
            page.locator("#workflow input[type=file]").set_input_files(path)
            ready()
            switch("Studio A")
            assert not audio_option.is_checked()
            assert page.evaluate("guiQueueJobs[0].project_audio") is False
            assert page.evaluate("guiQueueJobs.map(j=>j.status)") == ["staged"]
            assert not page.evaluate("collectPendingGuiMedia().length")
            assert page.evaluate("reviewDocument?.anchors[0].blocks[0].text") == edited
            review = Path(page.evaluate("reviewDocument.review_path"))
            switch("Studio B")
            assert not page.evaluate("guiQueueJobs.length")
            assert not page.evaluate("reviewDocument || translationReview")
            assert page.evaluate("collectPendingGuiMedia().length") == 1
            close_ready("project-recovery")
            page.reload()
            ready()
            switched("Studio B")
            assert page.evaluate("collectPendingGuiMedia().length") == 1
            assert "/api/v1/transcriptions/start" not in operations
            from uuid import uuid4

            catalog = args.root / "state" / "workstate"
            original = next(catalog.glob("Studio A--*.workspace.json"))
            copy = json.loads(original.read_text(encoding="utf-8"))
            copy.update(name="Studio C", workspace_id=str(uuid4()))
            duplicate = catalog / f"Studio C--{copy['workspace_id']}.workspace.json"
            duplicate.write_text(json.dumps(copy), encoding="utf-8")
            page.locator("#gui-locale").select_option("pl")
            page.evaluate("()=>showGuiStage('saved')")
            page.evaluate("()=>refreshWorkspaces()")
            dialog = page.locator("#remove-workspace-dialog")

            def select_for_removal(name):
                page.wait_for_function(
                    "name=>[...workspaceList.options].some(o=>o.dataset.name===name)", arg=name
                )
                page.evaluate(
                    """name=>{
                  const options = [...workspaceList.options];
                  workspaceList.value = options.find(o=>o.dataset.name===name).value;
                  workspaceList.dispatchEvent(new Event('change'));
                  deleteWorkspaceButton.click();
                }""",
                    name,
                )
                assert name in dialog.inner_text()
                assert "wyeksportowanych" in dialog.inner_text()

            def remove_selected(shared=False):
                dialog.locator("#confirm-remove-workspace").click()
                dialog.locator("button").first.wait_for()
                page.wait_for_function(
                    "()=>!document.querySelector('#remove-workspace-dialog button').disabled"
                )
                assert "Usunięto zapis" in dialog.inner_text(), dialog.inner_text()
                if "Studio B" in dialog.inner_text():
                    assert "Otwórz pusty projekt" in dialog.inner_text()
                    assert "niedostępnych katalogów zapisów: 1" in dialog.inner_text()
                    assert "Zachowano wszystkie pliki" in dialog.inner_text()
                    assert "Liczba usuniętych" not in dialog.inner_text()
                if shared:
                    assert f"Plik {review.name} nie został usunięty" in dialog.inner_text()
                    assert "powiązany zapis Studio C" in dialog.inner_text()
                dialog.locator("button").first.click()

            page.evaluate("()=>showGuiStage('workspace')")
            menu.click()
            row = panel.locator(".saved-project-row").filter(has_text="Studio A")
            remove = row.locator(".remove-project")
            assert remove.inner_text() == "Usuń projekt"
            remove.click()
            assert "Studio A" in dialog.inner_text()
            page.keyboard.press("Escape")
            dialog.wait_for(state="detached")
            assert review.is_file()
            remove.click()
            remove_selected(shared=True)
            dialog.wait_for(state="detached")
            assert review.is_file()
            assert not row.count()
            page.keyboard.press("Escape")
            panel.wait_for(state="hidden")
            page.evaluate("()=>showGuiStage('saved')")
            select_for_removal("Studio C")
            remove_selected()
            dialog.wait_for(state="detached")
            assert result.exists() and path.exists() and not review.exists()
            assert page.evaluate("activeWorkspaceName") == "Studio B"
            locations = args.root / "state" / "workspace-locations.json"
            history = json.loads(locations.read_text(encoding="utf-8"))
            history["catalogs"].append(str(args.root / "offline"))
            locations.write_text(json.dumps(history), encoding="utf-8")
            prompts = []

            def record_prompt(prompt):
                prompts.append(prompt.type)
                prompt.accept()

            page.on("dialog", record_prompt)
            select_for_removal("Studio B")
            assert "Usunąć otwarty projekt" in dialog.inner_text()
            with page.expect_navigation():
                remove_selected()
            ready()
            assert not prompts, prompts
            assert page.evaluate("activeWorkspaceName") not in {"Studio A", "Studio B"}
            assert not page.evaluate("collectPendingGuiMedia().length")
            assert not list((args.root / "state" / "workstate").glob("Studio*.workspace.json"))
        elif args.phase == "drop":
            # The WebView2 host resolves file objects to filesystem paths. Use
            # synthetic responses here to check that no recording body is uploaded.
            page.evaluate("""()=>{
              window.received=[];
              addSelectedGuiFiles=async files=>window.received.push(files);
              const respond=(message,names)=>{
                const files=names.map(name=>({name,path:'/fixtures/'+name}));
                window.testReceive({data:{type:'media-result', id:message.id, files}});
              };
              window.chrome.webview.postMessageWithAdditionalObjects=(message,files)=>{
                if(message.type==='drop-media')respond(message,files.map(file=>file.name));
              };
              window.chrome.webview.postMessage=message=>{
                if(message.type==='pick-media')respond(message,['pick.wav']);
              };
              const zone=document.querySelector("#gui-queue-drop");
              const dataTransfer=new DataTransfer();
              for (const name of ['episode-A.wav','episode-B.wav','odcinek ż.mp4'])
                dataTransfer.items.add(new File(['fixture'],name));
              const options={bubbles:true,cancelable:true,dataTransfer};
              window.tryDrop=selector=>{
                const target=zone.querySelector(selector);
                target.dispatchEvent(new DragEvent('dragover',options));
                if (!zone.classList.contains('drop-ready')) throw Error("No drop feedback");
                target.dispatchEvent(new DragEvent('drop',options));
              };
              tryDrop("h2");
            }""")
            page.wait_for_function("()=>received.length===1 && !guiMediaImportBusy")
            for n, selector in enumerate(("#gui-recordings", "#gui-add-audio"), start=2):
                page.evaluate("s=>tryDrop(s)", selector)
                page.wait_for_function("n=>received.length===n&&!guiMediaImportBusy", arg=n)
            page.locator("#gui-add-audio").click()
            page.wait_for_function("()=>received.length===4")
            assert page.evaluate("received.map(group=>group.map(f=>f.name))") == [
                *[["episode-A.wav", "episode-B.wav", "odcinek ż.mp4"]] * 3,
                ["pick.wav"],
            ]
            assert not page.locator("#gui-queue-drop.drop-ready").count()
            assert "/api/v1/selected-media/upload" not in operations
        elif args.phase == "rejection":
            paths = []
            for index in (1, 2):
                folder = args.root / str(index)
                folder.mkdir()
                path = folder / "Lecture.wav"
                with wave.open(str(path), "wb") as audio:
                    audio.setparams((1, 2, 16000, 0, "NONE", ""))
                    audio.writeframes(bytes([index, 0]) * 16000)
                paths.append(str(path))
            page.locator("#workflow input[type=file]").set_input_files(paths)
            ready()
            plan = page.locator("#workflow button[value=dry-run]")
            plan.click()
            ready()
            status = page.locator("#operation-status")
            assert "GUI_RECORDING_ID_COLLISION" in status.inner_text(), status.inner_text()
            ids = page.locator("#gui-audio-choices input:not([type])")
            ids.first.fill("Part:1")
            ids.last.fill("Part-2")
            plan.click()
            ready()
            assert "GUI_PATH_REJECTED" in status.inner_text(), status.inner_text()
            assert page.evaluate("()=>saveAutomaticWorkspace(true)")
            page.evaluate("()=>document.querySelector('#save-workspace').click()")
            page.wait_for_function("()=>!workspaceExplicitSaveBusy")
            assert page.evaluate("()=>Boolean(activeWorkspaceId)")
            assert page.evaluate("collectSavedGuiPlans().length") == 0
            close_ready("bad-id")
            page.reload()
            ready()
            assert ids.first.input_value() == "Part:1"
            assert ids.last.input_value() == "Part-2"
            assert ids.first.get_attribute("aria-invalid") == "true"
            ids.first.fill("Part-1")
            assert page.evaluate("()=>saveAutomaticWorkspace(true)")
            assert ids.first.evaluate("node=>node===document.activeElement")
            plan.click()
            ready()
            assert page.evaluate("collectSavedGuiPlans().length") == 2, status.inner_text()
            page.evaluate("""()=>{
                window.originalPost=workspacePost;
                workspacePost=async (path,...args)=>{
                  if (path.endsWith('/save')) throw new Error('test write failure');
                  return window.originalPost(path,...args);
                };
                window.testReceive({data:{type:'prepare-close',id:'disk-full'}});
            }""")
            page.wait_for_function("()=>window.testReplies.some(r=>r.id==='disk-full')")
            assert not page.evaluate("window.testReplies.find(r=>r.id==='disk-full').ok")
            assert ids.first.input_value() == "Part-1"
            page.evaluate("()=>{workspacePost=window.originalPost}")
            close_ready("recovered")
        elif args.phase == "tracks":
            picker = page.locator("#workflow input[type=file]")
            page.evaluate("""()=>{
                window.progressSteps=[];
                const original=HTMLDialogElement.prototype.showModal;
                HTMLDialogElement.prototype.showModal=function(){
                  original.call(this);
                  if (this.matches('.gui-media-progress')){
                    const label=this.querySelector('[role=status]');
                    progressSteps.push([label.textContent,
                      getComputedStyle(label,'::before').backgroundImage.includes('gear.svg')]);
                  }
                };
            }""")
            for prefix, selected in [("s3e01", 4), ("s3e02", 3), ("s3e03", 2)]:
                tracks = [args.root / f"{prefix}-{label}.wav" for label in "ABCD"]
                for i, track in enumerate(tracks):
                    with wave.open(str(track), "wb") as audio:
                        audio.setparams((1, 2, 16000, 0, "NONE", ""))
                        audio.writeframes(bytes([i + 1, 0]) * 16000)
                picker.set_input_files(tracks)
                checks = page.locator("#episode-tracks input")
                checks.first.wait_for()
                assert checks.count() == 4
                for i in range(selected, 4):
                    checks.nth(i).uncheck()
                page.locator("#combine-tracks").click()
                ready()
            titles = [args.root / f"Lecture  - Długi tytuł {i} {'x' * 81}.wav" for i in range(2)]
            for i, path in enumerate(titles):
                path.write_bytes(tracks[i].read_bytes())
            picker.set_input_files(titles)
            page.locator("#keep-tracks-separate").click()
            ready()
            assert page.evaluate("progressSteps.some(([text,gear])=>gear&&text.includes('1/4'))")
            assert not page.locator(".gui-media-progress").count()
            for selector in ("#gui-audio-choices", "#operation-status"):
                shown = page.locator(selector + " .gui-filename").evaluate_all("""nodes=>
                    nodes.slice(-2).map(n=>[n.textContent,n.title,getComputedStyle(n).display])""")
                assert len(shown) == 2, shown
                for (line, title, display), path in zip(shown, titles, strict=True):
                    assert line.endswith(".wav") and "..." in line and len(line) <= 62
                    assert title == path.name and display == "block"
            sizes = "guiAudioEpisodes().map(e => e.files.length)"
            expected = [4, 3, 1, 2, 1, 1, 1, 1]
            assert page.evaluate(sizes) == expected
            page.locator("#workflow button[value=dry-run]").click()
            ready()
            assert page.evaluate("collectSavedGuiPlans().length") == len(expected), page.locator(
                "#operation-status"
            ).inner_text()
            assert page.locator(".plan-table .gui-filename").count() == 14
            rows = page.locator(".plan-table tbody tr")
            assert rows.count() == len(expected)
            assert not page.locator("#operation-summary .result-card").count()
            for index, title in enumerate(titles, start=6):
                row = rows.nth(index)
                assert row.locator(".plan-job-name").get_attribute("title") == title.stem
                assert (
                    row.locator(".plan-output").get_attribute("title")
                    == title.stem + "_results.json"
                )
                assert row.locator(".gui-filename").get_attribute("title") == title.name
                assert len(row.locator(".plan-output").inner_text()) <= 54
            assert not page.locator(".gui-media-progress").count()
            close_ready("mixed-episodes")
            page.reload()
            ready()
            assert page.evaluate(sizes) == expected
            assert page.evaluate("collectSavedGuiPlans().length") == len(expected)
            assert rows.count() == len(expected)
            assert not page.locator("#workflow input[name=confirmed]").is_checked()
        elif args.phase == "race":
            sources = [args.root / name for name in ["s2e01-A.wav", "s2e01-B.wav"]]
            for i, source in enumerate(sources):
                with wave.open(str(source), "wb") as audio:
                    audio.setparams((1, 2, 16000, 0, "NONE", ""))
                    audio.writeframes(bytes([i + 8, 0]) * 16000)
            page.locator("#workflow input[type=file]").set_input_files(sources)
            page.locator("#combine-tracks").click()
            ready()
            page.evaluate("""()=>{window.planRaceOriginal=workspacePost;window.planRaceHeld=false;
              workspacePost=async (...args)=>{const response=await window.planRaceOriginal(...args);
                if(args[0]==='/api/v1/workspaces/save'&&!window.planRaceHeld){window.planRaceHeld=true;
                  await new Promise(resolve=>window.releasePlanSave=resolve);}return response;};
              void saveAutomaticWorkspace(true);} """)
            page.wait_for_function("()=>typeof window.releasePlanSave==='function'")
            page.locator("#workflow button[value=dry-run]").click()
            page.wait_for_function("()=>!guiBatchBusy&&guiSavedPlans.length===1")
            page.evaluate("()=>window.releasePlanSave()")
            ready()
            page.evaluate("()=>{workspacePost=window.planRaceOriginal;}")
            assert page.evaluate("collectSavedGuiPlans().length") == 1
            close_ready("plan-created-during-save")
            page.reload()
            ready()
            assert page.evaluate("collectSavedGuiPlans().length") == 1
            (args.root / "race-proof.json").write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "late_save_response_preserves_new_plan": True,
                        "plan_survives_followup_save_and_reload": True,
                        "queue_started": False,
                    }
                )
            )
        elif args.phase == "variations":
            sources = [
                args.root / name
                for name in ["s1e01-A.wav", "s1e01-B.wav", "s1e02-A.wav", "s1e01-C.wav"]
            ]
            for i, source in enumerate(sources):
                with wave.open(str(source), "wb") as audio:
                    audio.setparams((1, 2, 16000, 0, "NONE", ""))
                    audio.writeframes(bytes([i + 4, 0]) * 16000)
            page.locator("#workflow input[type=file]").set_input_files(sources[:3])
            page.locator("#combine-tracks").click()
            ready()
            page.locator("#workflow button[value=dry-run]").click()
            page.wait_for_function("()=>!guiBatchBusy&&collectSavedGuiPlans().length===2")
            page.locator("#gui-audio-choices li").filter(has_text="s1e01-A.wav").locator(
                "select[data-episode-language]"
            ).select_option("en")
            assert page.evaluate("collectSavedGuiPlans().length") == 1
            page.locator("#workflow button[value=dry-run]").click()
            page.wait_for_function("()=>!guiBatchBusy&&collectSavedGuiPlans().length===2")
            page.locator("#workflow input[type=file]").set_input_files(sources[3:])
            page.locator("#combine-tracks").click()
            ready()
            assert page.evaluate("collectSavedGuiPlans().length") == 1
            assert "s1e02-A.wav" in page.locator(".plan-table").inner_text()
            assert not page.locator("#workflow input[name=confirmed]").is_checked()
            close_ready("changed-group-keeps-other-plan")
            exported = page.evaluate("async()=> (await saveUserProfile()).profile")
            page.locator("#user-profile-file").set_input_files(
                {
                    "name": "synthetic-export.json",
                    "mimeType": "application/json",
                    "buffer": json.dumps(exported).encode(),
                }
            )
            ready()
            assert page.evaluate("collectSavedGuiPlans().length") == 1
            assert page.evaluate("guiQueueJobs.every(job=>job.status==='staged')")
            (args.root / "variation-proof.json").write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "changed_options_invalidate_only_affected_episode": True,
                        "changed_group_invalidate_only_affected_episode": True,
                        "profile_roundtrip_preserves_active_plan": True,
                        "queue_started": False,
                    }
                )
            )
        elif args.phase == "save":
            sources = [args.root / name for name in ["s0e01-A.wav", "s0e01-B.wav", "s0e02-A.wav"]]
            for i, source in enumerate(sources):
                with wave.open(str(source), "wb") as audio:
                    audio.setparams((1, 2, 16000, 0, "NONE", ""))
                    audio.writeframes(bytes([i, 0]) * 16000)
            page.locator("#workflow input[type=file]").set_input_files(sources[:2])
            page.locator("#combine-tracks").click()
            ready()
            page.locator("#workflow button[value=dry-run]").click()
            page.wait_for_function("()=>!guiBatchBusy&&guiSavedPlans.length===1")
            close_ready("planned-before-profile")
            profile = (
                Path(__file__).resolve().parents[1]
                / "tests/manual/profile-transfer-v1/ewp-profile-test-v1.json"
            )
            page.locator("#user-profile-file").set_input_files(profile)
            ready()
            page.evaluate(
                "()=>{guiLocale='en';document.querySelector('#gui-locale').value='en';translateGui();}"
            )
            page.locator("#workflow input[type=file]").set_input_files(sources[2:])
            ready()
            assert page.evaluate("collectSavedGuiPlans().length") == 1
            assert page.locator(".plan-table tbody tr").count() == 1
            assert (
                page.evaluate("guiBatchPlan") is None
            )  # The independent new episode needs a plan.
            close_ready("save-with-new-episode")
            saved = page.evaluate("async()=> (await saveUserProfile()).profile")
            (args.root / "synthetic-profile.json").write_text(json.dumps(saved))
            (args.root / "save-proof.json").write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "phase": "save",
                        "pending_media": 3,
                        "pending_plans": 1,
                        "queue_started": False,
                    }
                )
            )
        else:
            assert not any(
                path in {"/api/v1/dry-run", "/api/v1/plans/revalidate", "/api/v1/transcriptions"}
                for path in operations
            ), operations
            assert page.evaluate("collectPendingGuiMedia().length") == 3
            assert page.evaluate("collectSavedGuiPlans().length") == 1
            assert page.locator(".plan-table tbody tr").count() == 1
            assert not page.locator("#workflow input[name=confirmed]").is_checked()
            assert page.evaluate("guiQueueJobs.length") == 0
            # Remove only the new unplanned synthetic episode. The restored grouped plan
            # must stage after fresh confirmation without another Plan button click.
            page.evaluate("()=>showGuiStage('workspace')")
            page.locator("#gui-audio-choices li").filter(has_text="s0e02-A.wav").get_by_role(
                "button", name="Remove from list"
            ).click()
            assert page.evaluate("guiBatchPlan.results.length") == 1
            page.locator("#workflow input[name=confirmed]").check()
            page.locator("#workflow button[value=transcriptions]").click()
            page.wait_for_function("()=>!guiBatchBusy")
            assert page.evaluate("guiQueueJobs.length") == 1, page.locator(
                "#operation-status"
            ).inner_text()
            assert page.evaluate("guiQueueJobs[0].status") == "staged"
            assert "/api/v1/plans/revalidate" in operations
            assert "/api/v1/dry-run" not in operations
            assert page.evaluate("Object.keys(guiQueueJobs[0].group_sources).length") == 2
            close_ready("group-staged-after-restart")
            (args.root / "restore-proof.json").write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "phase": "restore",
                        "automatic_dry_run": False,
                        "automatic_staging": False,
                        "fresh_confirmation": True,
                        "explicit_revalidation": True,
                        "group_sources": 2,
                        "queue_started": False,
                    }
                )
            )
        assert not errors, errors
        assert not external, "Unexpected external request"
        browser.close()
    print("PASS:", args.phase)


if __name__ == "__main__":
    main()
