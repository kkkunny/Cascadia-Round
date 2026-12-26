#!/usr/bin/env python3
"""Download pinned upstream source fonts and extract the files needed for building."""
from __future__ import annotations

import argparse
import hashlib
import sys
import tempfile
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
CHUNK_SIZE = 1024 * 1024


@dataclass(frozen=True)
class Source:
    name: str
    url: str
    sha256: str
    dest_dir: str
    members: tuple[tuple[str, str], ...]


SOURCES = (
    Source(
        name="Cascadia Code 2407.24",
        url="https://github.com/microsoft/cascadia-code/releases/download/v2407.24/CascadiaCode-2407.24.zip",
        sha256="e67a68ee3386db63f48b9054bd196ea752bc6a4ebb4df35adce6733da50c8474",
        dest_dir="cascadia",
        members=(
            ("ttf/static/CascadiaCode-Regular.ttf", "CascadiaCode-Regular.ttf"),
            ("ttf/static/CascadiaCode-Italic.ttf", "CascadiaCode-Italic.ttf"),
            ("ttf/static/CascadiaCode-SemiBold.ttf", "CascadiaCode-SemiBold.ttf"),
            ("ttf/static/CascadiaCode-SemiBoldItalic.ttf", "CascadiaCode-SemiBoldItalic.ttf"),
            ("ttf/static/CascadiaCode-Bold.ttf", "CascadiaCode-Bold.ttf"),
            ("ttf/static/CascadiaCode-BoldItalic.ttf", "CascadiaCode-BoldItalic.ttf"),
        ),
    ),
    Source(
        name="Maple Mono CN 7.9 (unhinted)",
        url="https://github.com/subframe7536/maple-font/releases/download/v7.9/MapleMono-CN-unhinted.zip",
        sha256="d41cb72721e99cfe4fbd1a7b0f182a013457de46aa612018f924dd024699d3b9",
        dest_dir="maple",
        members=(
            ("MapleMono-CN-Regular.ttf", "MapleMono-CN-Regular.ttf"),
            ("MapleMono-CN-SemiBold.ttf", "MapleMono-CN-SemiBold.ttf"),
            ("MapleMono-CN-Bold.ttf", "MapleMono-CN-Bold.ttf"),
        ),
    ),
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, destination: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "Cascadia-Round-CN-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as handle:
        while True:
            chunk = response.read(CHUNK_SIZE)
            if not chunk:
                break
            handle.write(chunk)


def fetch(source: Source, force: bool) -> None:
    dest_dir = SRC / source.dest_dir
    targets = [(dest_dir / output_name, member) for member, output_name in source.members]
    if not force and all(target.is_file() for target, _ in targets):
        print(f"{source.name}: source files already present, skipping download")
        return

    dest_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".font-fetch-", dir=ROOT) as temp_dir:
        archive = Path(temp_dir) / "archive.zip"
        print(f"{source.name}: downloading {source.url}")
        download(source.url, archive)
        digest = sha256_file(archive)
        if digest != source.sha256:
            raise SystemExit(
                f"SHA-256 mismatch for {source.name}: expected {source.sha256}, got {digest}"
            )
        with zipfile.ZipFile(archive) as zf:
            for target, member in targets:
                try:
                    data = zf.read(member)
                except KeyError as exc:
                    raise SystemExit(f"{source.name}: missing archive member {member!r}") from exc
                temp_target = target.with_suffix(target.suffix + ".tmp")
                temp_target.write_bytes(data)
                temp_target.replace(target)
                print(f"  extracted {member} -> {target.relative_to(ROOT)}")
        print(f"{source.name}: SHA-256 verified ({digest[:16]}...)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="download and replace existing source files")
    args = parser.parse_args()
    for source in SOURCES:
        fetch(source, args.force)
    print("Source fonts are ready under src/.")


if __name__ == "__main__":
    main()
