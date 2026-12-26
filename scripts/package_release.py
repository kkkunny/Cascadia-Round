#!/usr/bin/env python3
"""Create the distributable zip and place the license next to the built fonts."""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    info_path = DIST / "build-info.json"
    if not info_path.is_file():
        raise SystemExit("dist/build-info.json not found; run scripts/build_font.py first")
    info = json.loads(info_path.read_text(encoding="utf-8"))
    version = info["version"]
    expected_fonts = {entry["file"] for entry in info["fonts"]}
    fonts = sorted(DIST.glob("CascadiaRoundCN-*.ttf"))
    if {path.name for path in fonts} != expected_fonts:
        raise SystemExit(
            f"Built fonts do not match dist/build-info.json: "
            f"missing={sorted(expected_fonts - {p.name for p in fonts})}, "
            f"extra={sorted({p.name for p in fonts} - expected_fonts)}"
        )

    shutil.copyfile(ROOT / "LICENSE", DIST / "LICENSE.txt")
    zip_path = DIST / f"CascadiaRoundCN-{version}.zip"
    if zip_path.exists():
        zip_path.unlink()

    top = f"CascadiaRoundCN-{version}"
    members: list[tuple[Path, str]] = [(font, font.name) for font in fonts]
    members.extend(
        [
            (DIST / "build-info.json", "build-info.json"),
            (ROOT / "LICENSE", "LICENSE"),
            (ROOT / "README.md", "README.md"),
            (ROOT / "requirements.txt", "requirements.txt"),
            (ROOT / "preview" / "specimen.png", "preview/specimen.png"),
            (ROOT / "scripts" / "fetch_sources.py", "scripts/fetch_sources.py"),
            (ROOT / "scripts" / "build_font.py", "scripts/build_font.py"),
            (ROOT / "scripts" / "package_release.py", "scripts/package_release.py"),
            (ROOT / "scripts" / "make_specimen.py", "scripts/make_specimen.py"),
        ]
    )
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path, arcname in members:
            zf.write(path, f"{top}/{arcname}")
    print(f"Created {zip_path.relative_to(ROOT)} ({zip_path.stat().st_size / 1048576:.1f} MiB)")
    print(f"SHA-256 {sha256_file(zip_path)}")
    for font in fonts:
        print(f"  {font.name}: {sha256_file(font)}")


if __name__ == "__main__":
    main()
