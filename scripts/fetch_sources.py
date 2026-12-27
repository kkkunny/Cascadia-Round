#!/usr/bin/env python3
"""Download pinned upstream source fonts, verify SHA-256, and extract build inputs."""
from __future__ import annotations

import argparse
import hashlib
import socket
import tempfile
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
CHUNK_SIZE = 1024 * 1024


@dataclass(frozen=True)
class ArchiveSource:
    name: str
    url: str
    sha256: str
    dest_dir: str
    members: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class FileSource:
    name: str
    url: str
    sha256: str
    dest: str


ARCHIVES = (
    ArchiveSource(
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
            ("ttf/static/CascadiaCodeNF-Regular.ttf", "CascadiaCodeNF-Regular.ttf"),
            ("ttf/static/CascadiaCodeNF-Italic.ttf", "CascadiaCodeNF-Italic.ttf"),
            ("ttf/static/CascadiaCodeNF-SemiBold.ttf", "CascadiaCodeNF-SemiBold.ttf"),
            ("ttf/static/CascadiaCodeNF-SemiBoldItalic.ttf", "CascadiaCodeNF-SemiBoldItalic.ttf"),
            ("ttf/static/CascadiaCodeNF-Bold.ttf", "CascadiaCodeNF-Bold.ttf"),
            ("ttf/static/CascadiaCodeNF-BoldItalic.ttf", "CascadiaCodeNF-BoldItalic.ttf"),
        ),
    ),
)

FILES = (
    FileSource(
        name="WenYuan Rounded SC Regular",
        url="https://raw.githubusercontent.com/takushun-wu/WenYuanFonts/v1.110/ttf/WenYuanRoundedSC-Regular.ttf",
        sha256="8609ea189b6cedef06f842486702a8132732eb98df11f2db161b04745cdd2bca",
        dest="wenyuan/WenYuanRoundedSC-Regular.ttf",
    ),
    FileSource(
        name="WenYuan Rounded SC SemiBold",
        url="https://raw.githubusercontent.com/takushun-wu/WenYuanFonts/v1.110/ttf/WenYuanRoundedSC-SemiBold.ttf",
        sha256="5f252ee51367ffa9c08700c615a50f440648160ba2881991f7249d8857239a48",
        dest="wenyuan/WenYuanRoundedSC-SemiBold.ttf",
    ),
    FileSource(
        name="WenYuan Rounded SC Bold",
        url="https://raw.githubusercontent.com/takushun-wu/WenYuanFonts/v1.110/ttf/WenYuanRoundedSC-Bold.ttf",
        sha256="f4a7b99dd1f1c6acc219d1f243719aa41e48a9f44182f380a6dac2e5458f48cf",
        dest="wenyuan/WenYuanRoundedSC-Bold.ttf",
    ),
    FileSource(
        name="Chiron GoRound TC Regular (400R)",
        url="https://raw.githubusercontent.com/chiron-fonts/chiron-go-round-tc/v1.012/STATIC_TTF/ChironGoRoundTC-400R.ttf",
        sha256="9735264b261b4a7e78eafb5db7fe33a7b4382a4779db3692c4ed2e690f78c61d",
        dest="chiron/ChironGoRoundTC-400R.ttf",
    ),
    FileSource(
        name="Chiron GoRound TC SemiBold (600SB)",
        url="https://raw.githubusercontent.com/chiron-fonts/chiron-go-round-tc/v1.012/STATIC_TTF/ChironGoRoundTC-600SB.ttf",
        sha256="3b6a028ef49df4015d9f91ba1858b6fae714c3da261ce6e5388d36ed91e0c1f2",
        dest="chiron/ChironGoRoundTC-600SB.ttf",
    ),
    FileSource(
        name="Chiron GoRound TC Bold (700B)",
        url="https://raw.githubusercontent.com/chiron-fonts/chiron-go-round-tc/v1.012/STATIC_TTF/ChironGoRoundTC-700B.ttf",
        sha256="c9f220d962ad213fc7032ba3a2559ed74d8be4e6171c7d6da41f2ebe6df39780",
        dest="chiron/ChironGoRoundTC-700B.ttf",
    ),
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, destination: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "Cascadia-Round-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as handle:
        while True:
            chunk = response.read(CHUNK_SIZE)
            if not chunk:
                break
            handle.write(chunk)


def fetch_archive(source: ArchiveSource, force: bool) -> None:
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
        print(f"{source.name}: SHA-256 verified; extracted {len(targets)} files")


def fetch_file(source: FileSource, force: bool) -> None:
    target = SRC / source.dest
    if not force and target.is_file():
        print(f"{source.name}: already present, skipping download")
        return

    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".font-fetch-", dir=ROOT) as temp_dir:
        download_path = Path(temp_dir) / "download.ttf"
        print(f"{source.name}: downloading {source.url}")
        download(source.url, download_path)
        digest = sha256_file(download_path)
        if digest != source.sha256:
            raise SystemExit(
                f"SHA-256 mismatch for {source.name}: expected {source.sha256}, got {digest}"
            )
        temp_target = target.with_suffix(target.suffix + ".tmp")
        temp_target.write_bytes(download_path.read_bytes())
        temp_target.replace(target)
        print(f"{source.name}: SHA-256 verified -> {target.relative_to(ROOT)}")


def force_ipv4() -> None:
    """Prefer IPv4 for GitHub downloads; broken IPv6 routes otherwise stall urllib."""
    original = socket.getaddrinfo

    def getaddrinfo_ipv4(host, port, family=0, type=0, proto=0, flags=0):
        return original(host, port, socket.AF_INET, type, proto, flags)

    socket.getaddrinfo = getaddrinfo_ipv4  # type: ignore[assignment]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="download and replace existing source files")
    args = parser.parse_args()
    force_ipv4()
    for archive in ARCHIVES:
        fetch_archive(archive, args.force)
    for source in FILES:
        fetch_file(source, args.force)
    print("Source fonts are ready under src/.")


if __name__ == "__main__":
    main()
