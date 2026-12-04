"""Keep the public website tied to verified releases, without app/private data uploads."""

import importlib.util
import json
import re
import shutil
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ewp_build_pages", ROOT / "tools/build_pages.py")
assert spec and spec.loader
pages = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pages)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.tags = []
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.urls.extend(value for key, value in attrs if key in {"href", "src"} and value)
        if tag == "script":
            self.scripts.append(dict(attrs).get("src"))


def test_built_pages_use_verified_release_and_only_local_browser_resources(tmp_path):
    output = tmp_path / "website"
    values = pages.build(output)
    latest = json.loads((ROOT / "releases/latest.json").read_text())
    for path in (output / "index.html", output / "pl/index.html"):
        text = path.read_text(encoding="utf-8")
        parsed = Links()
        parsed.feed(text)
        assert "{{" not in text and latest["installer_url"] in parsed.urls
        assert latest["installer_sha256"] in text
        prefix = "../" if path.parent.name == "pl" else ""
        assert parsed.scripts == [f"{prefix}assets/theme.js"]
        assert "iframe" not in parsed.tags
        assert "default-src 'none'" in text
        assert "font-src 'self'" in text
        assert "script-src 'self'" in text
        for url in parsed.urls:
            if not urlsplit(url).scheme and not url.startswith("#"):
                target = path.parent / url
                assert target.exists(), url
        assert parsed.urls.count(latest["installer_url"]) == 1
    assert values["VERSION"] == latest["version"]
    assert (output / "assets/logo.svg").read_bytes() == (
        ROOT / "src/ewp_transcripts/web_assets/brand/logo.svg"
    ).read_bytes()
    assert (output / "assets/theme.js").read_bytes() == (ROOT / "site/theme.js").read_bytes()
    assert {p.name for p in output.iterdir()} == {
        "index.html",
        "pl",
        "assets",
        ".nojekyll",
        "release.json",
    }


def test_built_pages_package_local_fonts_and_licenses(tmp_path):
    output = tmp_path / "website"
    pages.build(output)
    assets = output / "assets"
    brand = ROOT / "src/ewp_transcripts/web_assets/brand"
    fonts_and_notices = {
        "montserrat.woff2": brand,
        "Montserrat-OFL.txt": brand,
        "mono.woff2": brand,
        "NotoSansMono-OFL.txt": brand,
        "Tinos-Regular.woff2": ROOT / "site/fonts",
        "Tinos-Bold.woff2": ROOT / "site/fonts",
        "Tinos-OFL.txt": ROOT / "site/fonts",
    }
    css = (assets / "style.css").read_text(encoding="utf-8")
    css_urls = re.findall(r'url\("([^"]+)"\)', css)
    assert css_urls
    for url in css_urls:
        assert Path(url).name == url
        assert (assets / url).is_file()
    assert {url for url in css_urls if url.endswith(".woff2")} == {
        name for name in fonts_and_notices if name.endswith(".woff2")
    }
    for name, folder in fonts_and_notices.items():
        assert (assets / name).read_bytes() == (folder / name).read_bytes()


@pytest.mark.parametrize("mutation", ["unpublished", "unverified", "foreign-installer"])
def test_site_refuses_unpublished_or_unverified_or_foreign_download(tmp_path, mutation):
    root = tmp_path / "source"
    (root / "releases").mkdir(parents=True)
    latest = json.loads((ROOT / "releases/latest.json").read_text())
    version = latest["version"]
    shutil.copytree(ROOT / "releases" / version, root / "releases" / version)
    index_path = root / "releases" / version / "release.json"
    index = json.loads(index_path.read_text())
    if mutation == "unpublished":
        index["status"] = "unpublished-candidate"
    elif mutation == "unverified":
        latest["public_downloads_verified"] = False
    else:
        latest["installer_url"] = "https://example.invalid/installer.exe"
    index_path.write_text(json.dumps(index))
    (root / "releases/latest.json").write_text(json.dumps(latest))
    with pytest.raises(ValueError, match="verified release metadata"):
        pages.build(tmp_path / "output", root)
    assert not (tmp_path / "output").exists()


def test_pages_workflow_is_manual_owner_main_with_bounded_upload_and_permissions():
    workflow = yaml.safe_load((ROOT / ".github/workflows/pages.yml").read_text())
    assert set(workflow.get("on", workflow.get(True))) == {"workflow_dispatch"}
    build, deploy = workflow["jobs"]["build"], workflow["jobs"]["deploy"]
    for job in (build, deploy):
        assert "github.actor == github.repository_owner" in job["if"]
        assert "github.triggering_actor == github.repository_owner" in job["if"]
        assert "github.ref == 'refs/heads/main'" in job["if"]
        for step in job["steps"]:
            if "uses" in step:
                assert len(step["uses"].rsplit("@", 1)[1]) == 40
    assert build["permissions"] == {"contents": "read", "pages": "read"}
    assert deploy["permissions"] == {"pages": "write", "id-token": "write"}
    assert build["timeout-minutes"] == 5 and deploy["timeout-minutes"] == 10
    assert deploy["environment"]["name"] == "github-pages"
    assert deploy["needs"] == "build"
    for step in build["steps"]:
        if step.get("name") == "Upload only the static website":
            assert step["with"]["path"] == "${{ runner.temp }}/ewp-pages"
        if step.get("name") == "Configure existing Pages site":
            assert step["with"]["enablement"] is False


def test_pages_passes_attempt_specific_artifact_from_completed_build_to_deploy():
    workflow = yaml.safe_load((ROOT / ".github/workflows/pages.yml").read_text())
    build, deploy = workflow["jobs"]["build"], workflow["jobs"]["deploy"]
    package = next(step for step in build["steps"] if step.get("id") == "package")
    upload = next(
        step for step in build["steps"] if step.get("name") == "Upload only the static website"
    )
    deployment = next(step for step in deploy["steps"] if step.get("id") == "deployment")
    assert "${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}" in package["run"]
    assert build["outputs"]["artifact_name"] == "${{ steps.package.outputs.name }}"
    assert upload["with"]["name"] == "${{ steps.package.outputs.name }}"
    assert deployment["with"]["artifact_name"] == "${{ needs.build.outputs.artifact_name }}"
    assert all("upload" not in step.get("uses", "") for step in deploy["steps"])
