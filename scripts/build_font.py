#!/usr/bin/env python3
"""Build Cascadia Round CN: Cascadia Code Latin + Maple Mono CN CJK at 2:1."""
from __future__ import annotations

import argparse
import json
import logging
import shutil
import sys
import tempfile
import time
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from fontTools.merge import Merger
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables.ttProgram import Program

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "src"
DEFAULT_OUTPUT_DIR = ROOT / "dist"

FAMILY = "Cascadia Round CN"
VERSION = "1.000"
BASE_UPM = 2048
CELL_WIDTH_UNITS = 1200  # Cascadia Code advance width: 1200 / 2048 em

COPYRIGHT = (
    "Cascadia Code © 2019-Present Microsoft Corporation (Reserved Font Name: Cascadia Code); "
    "Maple Mono © 2022 The Maple Mono Project Authors; "
    "Chinese glyphs derived from Resource Han Rounded © 2018-2022 Cyano Hao "
    "and Source Han Sans © 2014-2021 Adobe; merged derivative Cascadia Round CN."
)
LICENSE_DESCRIPTION = "This Font Software is licensed under the SIL Open Font License, Version 1.1."
LICENSE_URL = "https://openfontlicense.org"
DESCRIPTION = (
    "Cascadia Code 2407.024 Latin/symbols merged with Maple Mono CN 7.900 Chinese/Japanese "
    "glyphs. Latin cells are 0.5em; East Asian wide/fullwidth cells are 1em (strict 2:1)."
)

DROP_CJK_TABLES = (
    "GSUB", "GPOS", "GDEF", "BASE", "JSTF", "MATH", "kern",
    "vhea", "vmtx", "VORG", "DSIG", "STAT", "meta", "gasp",
    "prep", "fpgm", "cvt ", "hdmx", "VDMX", "LTSH", "PCLT",
    "FFTM", "MVAR", "HVAR", "fvar", "avar", "cvar", "VVAR", "gvar",
)


@dataclass(frozen=True)
class StyleSpec:
    name: str
    cascadia_file: str
    maple_file: str
    weight: int
    italic: bool


STYLES = (
    StyleSpec("Regular", "CascadiaCode-Regular.ttf", "MapleMono-CN-Regular.ttf", 400, False),
    StyleSpec("Italic", "CascadiaCode-Italic.ttf", "MapleMono-CN-Regular.ttf", 400, True),
    StyleSpec("SemiBold", "CascadiaCode-SemiBold.ttf", "MapleMono-CN-SemiBold.ttf", 600, False),
    StyleSpec("SemiBold Italic", "CascadiaCode-SemiBoldItalic.ttf", "MapleMono-CN-SemiBold.ttf", 600, True),
    StyleSpec("Bold", "CascadiaCode-Bold.ttf", "MapleMono-CN-Bold.ttf", 700, False),
    StyleSpec("Bold Italic", "CascadiaCode-BoldItalic.ttf", "MapleMono-CN-Bold.ttf", 700, True),
)


def style_key(name: str) -> str:
    return name.replace(" ", "").lower()


def postscript_name(spec: StyleSpec) -> str:
    return f"{FAMILY.replace(' ', '')}-{spec.name.replace(' ', '')}"


def legacy_names(spec: StyleSpec) -> tuple[str, str]:
    if spec.name in {"Regular", "Italic", "Bold", "Bold Italic"}:
        return FAMILY, spec.name
    stem = spec.name[: -len(" Italic")] if spec.italic else spec.name
    return f"{FAMILY} {stem}", ("Italic" if spec.italic else "Regular")


def output_path(output_dir: Path, spec: StyleSpec) -> Path:
    return output_dir / f"{postscript_name(spec)}.ttf"


def check_sources(styles: tuple[StyleSpec, ...]) -> None:
    missing: list[str] = []
    for spec in styles:
        for path in (
            SOURCE_DIR / "cascadia" / spec.cascadia_file,
            SOURCE_DIR / "maple" / spec.maple_file,
        ):
            if not path.is_file():
                missing.append(str(path))
    if missing:
        raise SystemExit(
            "Missing source font files:\n  "
            + "\n  ".join(missing)
            + "\nSee README.md for the download URLs and extraction list."
        )


def prepare_cjk_source(src: Path, dst: Path) -> None:
    font = TTFont(src)
    try:
        for tag in DROP_CJK_TABLES:
            if tag in font:
                del font[tag]
        # The merged font keeps Cascadia's Hinting tables; make sure the outlines
        # from the CJK font carry no stale instructions, especially after UPM scaling.
        if "glyf" in font:
            glyf = font["glyf"]
            for name in font.getGlyphOrder():
                glyph = glyf[name]
                if hasattr(glyph, "program"):
                    glyph.program = Program()
        scale_upem(font, BASE_UPM)
        font.save(dst)
    finally:
        font.close()


def translate_glyph(font: TTFont, glyph_name: str, dx: int) -> None:
    if not dx:
        return
    glyf = font["glyf"]
    glyph = glyf[glyph_name]
    if glyph.isComposite():
        for component in glyph.components:
            if hasattr(component, "x"):
                component.x += dx
            else:
                raise RuntimeError(
                    f"Cannot center composite glyph {glyph_name!r}: component has no x offset"
                )
    elif glyph.numberOfContours > 0:
        glyph.coordinates.translate((dx, 0))
    glyph.recalcBounds(glyf)


def normalize_fallback_widths(
    font: TTFont,
    base_codepoints: set[int],
    base_glyphs: set[str],
) -> tuple[int, int, int]:
    cmap = font.getBestCmap()
    zero_name = cmap.get(ord("0"))
    if not zero_name:
        raise RuntimeError("Cascadia Code digit zero is missing")
    cell_width = font["hmtx"].metrics[zero_name][0]
    if cell_width != CELL_WIDTH_UNITS:
        raise RuntimeError(f"Unexpected Cascadia cell width: {cell_width}")

    glyph_codepoints: dict[str, set[int]] = {}
    for codepoint, glyph_name in cmap.items():
        if codepoint not in base_codepoints:
            glyph_codepoints.setdefault(glyph_name, set()).add(codepoint)

    changed = 0
    for glyph_name, (old_width, old_lsb) in list(font["hmtx"].metrics.items()):
        if glyph_name in base_glyphs or old_width == 0:
            continue
        codepoints = glyph_codepoints.get(glyph_name, set())
        if codepoints:
            target_width = (
                cell_width * 2
                if any(
                    unicodedata.east_asian_width(chr(codepoint)) in {"W", "F"}
                    for codepoint in codepoints
                )
                else cell_width
            )
        else:
            target_width = min(
                (cell_width, cell_width * 2),
                key=lambda width: abs(width - old_width),
            )
        if old_width == target_width:
            continue
        dx = round((target_width - old_width) / 2)
        translate_glyph(font, glyph_name, dx)
        font["hmtx"].metrics[glyph_name] = (target_width, old_lsb + dx)
        changed += 1

    font["hhea"].advanceWidthMax = max(
        advance for advance, _ in font["hmtx"].metrics.values()
    )
    wide = sum(1 for advance, _ in font["hmtx"].metrics.values() if advance == cell_width * 2)
    return cell_width, changed, wide


def rewrite_names(font: TTFont, spec: StyleSpec) -> None:
    legacy_family, legacy_style = legacy_names(spec)
    ps_name = postscript_name(spec)
    full_name = f"{FAMILY} {spec.name}"
    entries = {
        0: COPYRIGHT,
        1: legacy_family,
        2: legacy_style,
        3: f"{VERSION};{ps_name};CascadiaCode-2407.024+MapleMono-CN-7.900",
        4: full_name,
        5: f"Version {VERSION}",
        6: ps_name,
        10: DESCRIPTION,
        13: LICENSE_DESCRIPTION,
        14: LICENSE_URL,
        16: FAMILY,
        17: spec.name,
    }
    name_table = font["name"]
    name_table.names = []
    for name_id, value in entries.items():
        for platform_id, encoding_id, language_id in ((3, 1, 0x409), (0, 3, 0)):
            name_table.setName(value, name_id, platform_id, encoding_id, language_id)


def set_style_metadata(font: TTFont, spec: StyleSpec) -> None:
    for tag in ("DSIG", "STAT", "fvar", "MVAR", "HVAR", "avar", "cvar", "VVAR"):
        if tag in font:
            del font[tag]

    os2 = font["OS/2"]
    head = font["head"]
    post = font["post"]
    os2.usWeightClass = spec.weight
    fs_selection = 1 << 7  # USE_TYPO_METRICS
    if spec.italic:
        fs_selection |= 1 << 0
    if spec.weight == 700:
        fs_selection |= 1 << 5
    if not spec.italic and spec.weight != 700:
        fs_selection |= 1 << 6
    os2.fsSelection = fs_selection
    os2.fsType = 0
    os2.panose.bProportion = 9
    os2.xAvgCharWidth = CELL_WIDTH_UNITS
    head.macStyle = (1 if spec.weight == 700 else 0) | (2 if spec.italic else 0)
    head.fontRevision = float(VERSION)
    post.isFixedPitch = 1

    try:
        os2.recalcUnicodeRanges(font)
        os2.recalcCodePageRanges(font)
    except Exception as exc:  # metadata only; never fail the build for this
        print(f"  warning: could not recalculate OS/2 coverage ranges: {exc}", file=sys.stderr)
    os2.xAvgCharWidth = CELL_WIDTH_UNITS


def build_style(spec: StyleSpec, prepared_cjk: Path, staging_dir: Path) -> Path:
    base_path = SOURCE_DIR / "cascadia" / spec.cascadia_file
    with TTFont(base_path, lazy=True) as base:
        base_codepoints = set(base.getBestCmap())
        base_glyphs = set(base.getGlyphOrder())
    merged = Merger().merge([str(base_path), str(prepared_cjk)])
    try:
        cell_width, changed, wide = normalize_fallback_widths(
            merged, base_codepoints, base_glyphs
        )
        rewrite_names(merged, spec)
        set_style_metadata(merged, spec)
        out_path = staging_dir / (postscript_name(spec) + ".ttf")
        merged.save(out_path, reorderTables=True)
        glyph_count = len(merged.getGlyphOrder())
        print(
            f"Built {out_path.name}: {glyph_count} glyphs, {changed} normalized, "
            f"{wide} double-width glyphs, cell={cell_width}"
        )
        return out_path
    finally:
        merged.close()


def finalize_family(staged: list[tuple[StyleSpec, Path]], output_dir: Path) -> list[Path]:
    reference_path = SOURCE_DIR / "cascadia" / "CascadiaCode-Regular.ttf"
    with TTFont(reference_path, lazy=True) as ref:
        ref_hhea = (ref["hhea"].ascent, ref["hhea"].descent, ref["hhea"].lineGap)
        ref_typo = (
            ref["OS/2"].sTypoAscender,
            ref["OS/2"].sTypoDescender,
            ref["OS/2"].sTypoLineGap,
        )
    win_ascent = 0
    win_descent = 0
    for _, path in staged:
        with TTFont(path, lazy=True) as font:
            win_ascent = max(win_ascent, font["OS/2"].usWinAscent)
            win_descent = max(win_descent, font["OS/2"].usWinDescent)

    outputs: list[Path] = []
    for spec, path in staged:
        with TTFont(path) as font:
            hhea = font["hhea"]
            os2 = font["OS/2"]
            hhea.ascent, hhea.descent, hhea.lineGap = ref_hhea
            os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = ref_typo
            os2.usWinAscent = win_ascent
            os2.usWinDescent = win_descent
            final_path = output_path(output_dir, spec)
            font.save(final_path, reorderTables=True)
            outputs.append(final_path)
            print(f"Finalized {final_path.name}")
    return outputs


def shaped_glyph_names(font_path: Path, text: str) -> list[str] | None:
    try:
        import uharfbuzz as hb
    except ImportError:
        return None
    with TTFont(font_path, lazy=True) as font_table:
        glyph_order = font_table.getGlyphOrder()
    blob = hb.Blob.from_file_path(str(font_path))
    face = hb.Face(blob)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [glyph_order[info.codepoint] for info in buf.glyph_infos]


def verify_font(path: Path, spec: StyleSpec) -> dict:
    errors: list[str] = []
    with TTFont(path) as font:
        cmap = font.getBestCmap()
        upm = font["head"].unitsPerEm
        if upm != BASE_UPM:
            errors.append(f"UPM {upm} != {BASE_UPM}")

        def width(ch: str) -> int | None:
            glyph_name = cmap.get(ord(ch))
            return font["hmtx"].metrics[glyph_name][0] if glyph_name else None

        latin = {ch: width(ch) for ch in "Aai0{}"}
        cjk_wide = {ch: width(ch) for ch in "中文国日，。、！（）：；「」『』【】あ"}
        if any(v != 1200 for v in latin.values()):
            errors.append(f"latin widths {latin}")
        if any(v != 2400 for v in cjk_wide.values()):
            errors.append(f"CJK/fullwidth widths {cjk_wide}")
        for ch in "“”—…":
            if width(ch) != 1200:
                errors.append(f"punctuation {ch!r} width {width(ch)}")

        cjk_count = sum(1 for cp in cmap if 0x4E00 <= cp <= 0x9FFF)
        if cjk_count < 20000:
            errors.append(f"CJK ideograph coverage too small: {cjk_count}")
        if len(cmap) < 23000:
            errors.append(f"cmap too small: {len(cmap)}")

        features: set[str] = set()
        for tag in ("GSUB", "GPOS"):
            if tag in font:
                features.update(fr.FeatureTag for fr in font[tag].table.FeatureList.FeatureRecord)
        base_path = SOURCE_DIR / "cascadia" / spec.cascadia_file
        with TTFont(base_path, lazy=True) as base_font:
            base_features: set[str] = set()
            for tag in ("GSUB", "GPOS"):
                if tag in base_font:
                    base_features.update(
                        fr.FeatureTag for fr in base_font[tag].table.FeatureList.FeatureRecord
                    )
        missing_features = sorted(base_features - features)
        if missing_features:
            errors.append(f"missing Cascadia OpenType feature(s): {missing_features}")
        if "calt" not in features:
            errors.append("missing OpenType feature calt")

        os2 = font["OS/2"]
        if os2.usWeightClass != spec.weight:
            errors.append(f"weight class {os2.usWeightClass} != {spec.weight}")
        if getattr(os2, "fsType", 0) != 0:
            errors.append(f"fsType {os2.fsType} != 0")
        if not font["post"].isFixedPitch:
            errors.append("post.isFixedPitch is not set")

        names = {}
        for record in font["name"].names:
            if record.platformID == 3 and record.langID == 0x409:
                names[record.nameID] = record.toUnicode()
        legacy_family, legacy_style = legacy_names(spec)
        expected_names = {
            1: legacy_family,
            2: legacy_style,
            6: postscript_name(spec),
            16: FAMILY,
            17: spec.name,
        }
        for name_id, expected in expected_names.items():
            if names.get(name_id) != expected:
                errors.append(f"nameID {name_id}: {names.get(name_id)!r} != {expected!r}")

        shaping_matches = None
        base_path = SOURCE_DIR / "cascadia" / spec.cascadia_file
        samples = ("a -> b", "x != y", "a === b")
        shaped_pairs = [(shaped_glyph_names(base_path, s), shaped_glyph_names(path, s)) for s in samples]
        if all(base is not None for base, _ in shaped_pairs):
            shaping_matches = all(base == ours for base, ours in shaped_pairs)
            if not shaping_matches:
                errors.append(f"OpenType shaping differs from Cascadia for {samples}")

        result = {
            "style": spec.name,
            "file": path.name,
            "bytes": path.stat().st_size,
            "glyphs": len(font.getGlyphOrder()),
            "cmap": len(cmap),
            "cjk_unified": cjk_count,
            "latin_width": 1200,
            "cjk_width": 2400,
            "shaping_matches_cascadia": shaping_matches,
            "family": names.get(1),
            "subfamily": names.get(2),
            "typographic_family": names.get(16),
            "typographic_subfamily": names.get(17),
        }
        if errors:
            raise AssertionError(f"{path.name}: " + "; ".join(errors))
        result["ok"] = True
        return result


def parse_only(value: str | None) -> set[str] | None:
    if not value:
        return None
    wanted = {style_key(part.strip()) for part in value.split(",") if part.strip()}
    known = {style_key(spec.name) for spec in STYLES}
    unknown = wanted - known
    if unknown:
        raise SystemExit(f"Unknown style(s): {', '.join(sorted(unknown))}")
    return wanted


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", help="Comma-separated styles, e.g. Regular,Bold,Italic")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()

    logging.getLogger("fontTools").setLevel(logging.ERROR)
    wanted = parse_only(args.only)
    styles = tuple(spec for spec in STYLES if wanted is None or style_key(spec.name) in wanted)
    if not styles:
        raise SystemExit("No styles selected")
    check_sources(styles)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    started = time.time()
    with tempfile.TemporaryDirectory(prefix=".cascadia-round-cn-", dir=ROOT) as tmp:
        temp = Path(tmp)
        prepared: dict[str, Path] = {}
        for spec in styles:
            if spec.maple_file not in prepared:
                out = temp / ("cjk-" + spec.maple_file)
                print(f"Preparing CJK source: {spec.maple_file}")
                prepare_cjk_source(SOURCE_DIR / "maple" / spec.maple_file, out)
                prepared[spec.maple_file] = out

        staged: list[tuple[StyleSpec, Path]] = []
        for spec in styles:
            staged.append((spec, build_style(spec, prepared[spec.maple_file], temp)))

        outputs = finalize_family(staged, args.output_dir)
        results = [verify_font(path, spec) for spec, path in staged]

    print(f"Built {len(outputs)} fonts in {time.time() - started:.1f}s")
    summary = {"family": FAMILY, "version": VERSION, "fonts": results}
    summary_path = args.output_dir / "build-info.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for item in results:
        print(
            f"OK {item['file']}: {item['bytes'] / 1024 / 1024:.1f} MiB; "
            f"{item['glyphs']} glyphs; {item['cjk_unified']} CJK ideographs; "
            f"Latin {item['latin_width']} / CJK {item['cjk_width']}; "
            f"shaping matches Cascadia={item['shaping_matches_cascadia']}"
        )


if __name__ == "__main__":
    main()
