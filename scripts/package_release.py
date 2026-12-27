#!/usr/bin/env python3
"""Create the versioned combined zip: all SC/TC TTFs at the archive root, nothing else."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
STYLE_NAMES = ("Regular", "Italic", "SemiBold", "SemiBoldItalic", "Bold", "BoldItalic")
VARIANT_CODES = ("SC", "TC")
EXPECTED_FONTS = tuple(
    f"CascadiaRound{variant}-{style}.ttf"
    for variant in VARIANT_CODES
    for style in STYLE_NAMES
)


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
    built = tuple(sorted(entry["file"] for entry in info["fonts"]))
    expected = tuple(sorted(EXPECTED_FONTS))
    if built != expected:
        missing = sorted(set(expected) - set(built))
        extra = sorted(set(built) - set(expected))
        raise SystemExit(
            "build-info.json does not contain the full SC+TC family; run a full "
            f"scripts/build_font.py build (missing={missing}, extra={extra})"
        )
    present = sorted(DIST.glob("CascadiaRound*.ttf"))
    if tuple(path.name for path in present) != expected:
        raise SystemExit(
            "dist/ contains unexpected or missing CascadiaRound*.ttf files: "
            f"{[p.name for p in present]}"
        )

    zip_path = DIST / f"CascadiaRound-{version}.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in EXPECTED_FONTS:
            zf.write(DIST / name, name)
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
        if names != list(EXPECTED_FONTS) or not all(name.endswith(".ttf") for name in names):
            raise SystemExit("internal error: release zip must contain exactly the 12 TTF files")
    print(f"Created {zip_path.relative_to(ROOT)} ({zip_path.stat().st_size / 1048576:.1f} MiB)")
    print(f"SHA-256 {sha256_file(zip_path)}")
    print(f"Contains only {len(names)} TTF files")


if __name__ == "__main__":
    main()
