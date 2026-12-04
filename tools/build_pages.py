"""Build the static EN/PL Pages site from independently verified public release metadata."""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/Polikles/ewp-transcripts"
ASSETS = (
    "logo.svg",
    "favicon.svg",
    "web-pattern-dark.svg",
    "web-pattern-light.svg",
    "LICENSE-ASSETS.txt",
    "montserrat.woff2",
    "Montserrat-OFL.txt",
    "mono.woff2",
    "NotoSansMono-OFL.txt",
)
SITE_FONTS = (
    "Tinos-Regular.woff2",
    "Tinos-Bold.woff2",
    "Tinos-OFL.txt",
)


def build(output: Path, root: Path = ROOT) -> dict[str, str]:
    latest = json.loads((root / "releases/latest.json").read_text())
    version = latest.get("version", "")
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Invalid public release version")
    index = json.loads((root / "releases" / version / "release.json").read_text())
    installer = f"{REPO}/releases/download/v{version}/EwP-Setup-{version}.exe"
    digest = latest.get("installer_sha256", "")
    if not (
        latest.get("schema") == "ewp-latest-public-release-v1"
        and latest.get("public_downloads_verified") is True
        and index.get("status") == "published"
        and index.get("version") == version
        and index.get("public_downloads_verified") is True
        and latest.get("installer_url") == installer
        and latest.get("release_url") == f"{REPO}/releases/tag/v{version}"
        and isinstance(digest, str)
        and re.fullmatch(r"[a-f0-9]{64}", digest)
        and any(
            a.get("name") == f"EwP-Setup-{version}.exe"
            and a.get("sha256") == digest
            and a.get("url") == installer
            for a in index.get("assets", [])
        )
    ):
        raise ValueError("Published, independently verified release metadata required")
    replacements = {
        "VERSION": version,
        "INSTALLER_URL": installer,
        "INSTALLER_SHA256": digest,
        "RELEASE_URL": latest["release_url"],
    }
    rendered = {}
    for language in ("en", "pl"):
        text = (root / "site" / f"{language}.html").read_text(encoding="utf-8")
        for key, value in replacements.items():
            text = text.replace("{{" + key + "}}", html.escape(value, quote=True))
        if "{{" in text:
            raise ValueError("Unresolved page template field")
        rendered[language] = text
    output.mkdir(parents=True, exist_ok=False)
    (output / "pl").mkdir()
    (output / "assets").mkdir()
    for language, text in rendered.items():
        target = output / "index.html" if language == "en" else output / "pl/index.html"
        target.write_text(text, encoding="utf-8")
    shutil.copyfile(root / "site/style.css", output / "assets/style.css")
    shutil.copyfile(root / "site/theme.js", output / "assets/theme.js")
    brand = root / "src/ewp_transcripts/web_assets/brand"
    for name in ASSETS:
        shutil.copyfile(brand / name, output / "assets" / name)
    for name in SITE_FONTS:
        shutil.copyfile(root / "site" / "fonts" / name, output / "assets" / name)
    (output / ".nojekyll").touch()
    (output / "release.json").write_text(json.dumps(latest, indent=2) + "\n")
    return replacements


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    result = build(arguments.output)
    print(f"Built EN/PL Pages site for public {result['VERSION']}: {arguments.output}")
