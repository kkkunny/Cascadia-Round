#!/usr/bin/env python3
"""Build Cascadia Round SC/TC: Cascadia Code Latin + regional rounded CJK at 2:1."""
from __future__ import annotations

import argparse
import json
import logging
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
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "src"
DEFAULT_OUTPUT_DIR = ROOT / "dist"

PROJECT = "Cascadia Round"
VERSION = "1.003"
BASE_UPM = 2048
CELL_WIDTH_UNITS = 1200
DOUBLE_CELL_UNITS = CELL_WIDTH_UNITS * 2
CASCADIA_VERSION = "Cascadia Code 2407.024"

LICENSE_DESCRIPTION = "This Font Software is licensed under the SIL Open Font License, Version 1.1."
LICENSE_URL = "https://openfontlicense.org"
CASCADIA_COPYRIGHT = (
    "Cascadia Code Copyright (c) 2019-Present Microsoft Corporation "
    "(Reserved Font Name: Cascadia Code)."
)

DROP_CJK_TABLES = (
    "GSUB", "GPOS", "GDEF", "BASE", "JSTF", "MATH", "kern",
    "vhea", "vmtx", "VORG", "DSIG", "STAT", "meta", "gasp",
    "prep", "fpgm", "cvt ", "hdmx", "VDMX", "LTSH", "PCLT",
    "FFTM", "MVAR", "HVAR", "fvar", "avar", "cvar", "VVAR", "gvar",
)


@dataclass(frozen=True)
class VariantSpec:
    code: str
    family: str
    ps_stem: str
    cjk_dir: str
    cjk_file: str
    cjk_weights: dict[str, int]
    source_label: str
    source_tag: str
    copyright_notice: str
    is_nf: bool
    min_cmap: int
    wide_samples: str
    wide_punctuation: str


@dataclass(frozen=True)
class StyleSpec:
    name: str
    cascadia_file: str
    cascadia_nf_file: str
    weight: int
    italic: bool
    cjk_key: str


STYLES = (
    StyleSpec("Regular", "CascadiaCode-Regular.ttf", "CascadiaCodeNF-Regular.ttf", 400, False, "regular"),
    StyleSpec("Italic", "CascadiaCode-Italic.ttf", "CascadiaCodeNF-Italic.ttf", 400, True, "regular"),
    StyleSpec("SemiBold", "CascadiaCode-SemiBold.ttf", "CascadiaCodeNF-SemiBold.ttf", 600, False, "semibold"),
    StyleSpec("SemiBold Italic", "CascadiaCode-SemiBoldItalic.ttf", "CascadiaCodeNF-SemiBoldItalic.ttf", 600, True, "semibold"),
    StyleSpec("Bold", "CascadiaCode-Bold.ttf", "CascadiaCodeNF-Bold.ttf", 700, False, "bold"),
    StyleSpec("Bold Italic", "CascadiaCode-BoldItalic.ttf", "CascadiaCodeNF-BoldItalic.ttf", 700, True, "bold"),
)

VARIANTS = (
    VariantSpec(
        code="SC",
        family="Cascadia Round SC",
        ps_stem="CascadiaRoundSC",
        cjk_dir="wenyuan",
        cjk_file="WenYuanRoundedSCVF.ttf",
        cjk_weights={"regular": 444, "semibold": 629, "bold": 733},
        source_label="WenYuan Rounded SC 1.110",
        source_tag="WenYuanRoundedSC-1.110",
        copyright_notice=(
            "WenYuan Fonts Copyright (c) 2024-2026 Takushun Wu and contributors "
            "(Reserved Font Names: WenYuan Rounded, 文渊圆体, 文源圆体). "
            "Portions (c) Adobe, Chiron Fonts, Shanggu Fonts and Noto Project Authors; "
            "see the repository LICENSE and licenses/WenYuanFonts-LICENSE.md."
        ),
        is_nf=False,
        min_cmap=31000,
        wide_samples="中文国日严格对齐测试",
        wide_punctuation="，。、！（）：；「」『』【】",
    ),
    VariantSpec(
        code="TC",
        family="Cascadia Round TC",
        ps_stem="CascadiaRoundTC",
        cjk_dir="chiron",
        cjk_file="ChironGoRoundTCVF.ttf",
        cjk_weights={"regular": 442, "semibold": 625, "bold": 730},
        source_label="Chiron GoRound TC 1.012",
        source_tag="ChironGoRoundTC-1.012",
        copyright_notice=(
            "Chiron GoRound TC Copyright 2024-2026 Tamcy; portions "
            "(c) 2014-2025 Adobe and 2016 The Nunito Sans Project Authors; "
            "see the repository LICENSE and licenses/ChironGoRoundTC-LICENSE.md."
        ),
        is_nf=False,
        min_cmap=45000,
        wide_samples="繁體中文測試嚴格對齊國",
        wide_punctuation="，。、！（）：；「」『』【】",
    ),
    VariantSpec(
        code="SCNF",
        family="Cascadia Round SC NF",
        ps_stem="CascadiaRoundSCNF",
        cjk_dir="wenyuan",
        cjk_file="WenYuanRoundedSCVF.ttf",
        cjk_weights={"regular": 444, "semibold": 629, "bold": 733},
        source_label="WenYuan Rounded SC 1.110",
        source_tag="WenYuanRoundedSC-1.110",
        copyright_notice=(
            "WenYuan Fonts Copyright (c) 2024-2026 Takushun Wu and contributors "
            "(Reserved Font Names: WenYuan Rounded, 文渊圆体, 文源圆体). "
            "Portions (c) Adobe, Chiron Fonts, Shanggu Fonts and Noto Project Authors; "
            "see the repository LICENSE and licenses/WenYuanFonts-LICENSE.md."
        ),
        is_nf=True,
        min_cmap=40000,
        wide_samples="中文国日严格对齐测试",
        wide_punctuation="，。、！（）：；「」『』【】",
    ),
    VariantSpec(
        code="TCNF",
        family="Cascadia Round TC NF",
        ps_stem="CascadiaRoundTCNF",
        cjk_dir="chiron",
        cjk_file="ChironGoRoundTCVF.ttf",
        cjk_weights={"regular": 442, "semibold": 625, "bold": 730},
        source_label="Chiron GoRound TC 1.012",
        source_tag="ChironGoRoundTC-1.012",
        copyright_notice=(
            "Chiron GoRound TC Copyright 2024-2026 Tamcy; portions "
            "(c) 2014-2025 Adobe and 2016 The Nunito Sans Project Authors; "
            "see the repository LICENSE and licenses/ChironGoRoundTC-LICENSE.md."
        ),
        is_nf=True,
        min_cmap=52000,
        wide_samples="繁體中文測試嚴格對齊國",
        wide_punctuation="，。、！（）：；「」『』【】",
    ),
)


def style_key(name: str) -> str:
    return name.replace(" ", "").lower()


def parse_only(value: str | None) -> set[str] | None:
    if not value:
        return None
    wanted = {style_key(part.strip()) for part in value.split(",") if part.strip()}
    known = {style_key(style.name) for style in STYLES}
    unknown = wanted - known
    if unknown:
        raise SystemExit(f"Unknown style(s): {', '.join(sorted(unknown))}")
    return wanted


def parse_variants(value: str) -> list[VariantSpec]:
    wanted = {part.strip().upper() for part in value.split(",") if part.strip()}
    known = {variant.code for variant in VARIANTS}
    unknown = wanted - known
    if unknown:
        raise SystemExit(f"Unknown variant(s): {', '.join(sorted(unknown))}")
    if not wanted:
        raise SystemExit("At least one variant is required")
    return [variant for variant in VARIANTS if variant.code in wanted]


def is_wide(codepoint: int) -> bool:
    return unicodedata.east_asian_width(chr(codepoint)) in {"W", "F"}


def postscript_name(variant: VariantSpec, style: StyleSpec) -> str:
    return f"{variant.ps_stem}-{style.name.replace(' ', '')}"


def legacy_names(variant: VariantSpec, style: StyleSpec) -> tuple[str, str]:
    if style.name in {"Regular", "Italic", "Bold", "Bold Italic"}:
        return variant.family, style.name
    stem = style.name[: -len(" Italic")] if style.italic else style.name
    return f"{variant.family} {stem}", ("Italic" if style.italic else "Regular")


def output_path(output_dir: Path, variant: VariantSpec, style: StyleSpec) -> Path:
    return output_dir / f"{postscript_name(variant, style)}.ttf"


def cascadia_file(variant: VariantSpec, style: StyleSpec) -> str:
    return style.cascadia_nf_file if variant.is_nf else style.cascadia_file


def check_sources(combos: list[tuple[VariantSpec, StyleSpec]]) -> None:
    missing: list[str] = []
    checked: set[Path] = set()
    for variant, style in combos:
        for path in (
            SOURCE_DIR / "cascadia" / cascadia_file(variant, style),
            SOURCE_DIR / variant.cjk_dir / variant.cjk_file,
        ):
            if path not in checked and not path.is_file():
                missing.append(str(path))
            checked.add(path)
    if missing:
        raise SystemExit(
            "Missing source font files:\n  "
            + "\n  ".join(sorted(missing))
            + "\nRun python scripts/fetch_sources.py (see README.md)."
        )


def prepare_cjk_source(src: Path, dst: Path, weight: int) -> None:
    font = TTFont(src)
    try:
        if "fvar" not in font:
            raise SystemExit(f"{src.name}: expected a variable font with a wght axis")
        axes = {axis.axisTag: axis for axis in font["fvar"].axes}
        if "wght" not in axes:
            raise SystemExit(f"{src.name}: variable font has no wght axis")
        axis = axes["wght"]
        if not axis.minValue <= weight <= axis.maxValue:
            raise SystemExit(
                f"{src.name}: requested wght={weight} outside {axis.minValue}..{axis.maxValue}"
            )
        location = {
            tag: (weight if tag == "wght" else spec.defaultValue)
            for tag, spec in axes.items()
        }
        instantiateVariableFont(font, location, inplace=True, updateFontNames=False)
        for tag in DROP_CJK_TABLES:
            if tag in font:
                del font[tag]
        # Cascadia's hinting tables are kept; the CJK outlines are rescaled from
        # UPM 1000 to 2048, so stale instructions are cleared.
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


def restrict_cmap(font: TTFont, allowed: set[int]) -> None:
    for table in font["cmap"].tables:
        mapping = getattr(table, "cmap", None)
        if mapping is None:
            continue
        for codepoint in [cp for cp in mapping if cp not in allowed]:
            del mapping[codepoint]


def normalize_cjk_widths(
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
            if not is_wide(codepoint):
                raise RuntimeError(
                    f"Non-wide fallback codepoint leaked into the CMAP: U+{codepoint:04X}"
                )
            glyph_codepoints.setdefault(glyph_name, set()).add(codepoint)

    changed = 0
    for glyph_name, (old_width, old_lsb) in list(font["hmtx"].metrics.items()):
        if glyph_name in base_glyphs or old_width == 0:
            continue
        codepoints = glyph_codepoints.get(glyph_name, set())
        if codepoints:
            target_width = DOUBLE_CELL_UNITS
        else:
            target_width = min(
                (CELL_WIDTH_UNITS, DOUBLE_CELL_UNITS),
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
    wide = sum(1 for advance, _ in font["hmtx"].metrics.values() if advance == DOUBLE_CELL_UNITS)
    return cell_width, changed, wide


def rewrite_names(font: TTFont, variant: VariantSpec, style: StyleSpec) -> None:
    legacy_family, legacy_style = legacy_names(variant, style)
    ps_name = postscript_name(variant, style)
    full_name = f"{variant.family} {style.name}"
    latin_family = "CascadiaCodeNF" if variant.is_nf else "CascadiaCode"
    latin_label = (
        "Cascadia Code NF 2407.024 Latin/symbols/Nerd Font icons"
        if variant.is_nf
        else f"{CASCADIA_VERSION} Latin/symbols"
    )
    entries = {
        0: f"{CASCADIA_COPYRIGHT} {variant.copyright_notice} Merged derivative: {variant.family}.",
        1: legacy_family,
        2: legacy_style,
        3: f"{VERSION};{ps_name};{latin_family}-2407.024+{variant.source_tag}",
        4: full_name,
        5: f"Version {VERSION}",
        6: ps_name,
        10: (
            f"{variant.family}: {latin_label} merged with "
            f"{variant.source_label} CJK glyphs at an exact 2:1 cell grid."
        ),
        13: LICENSE_DESCRIPTION,
        14: LICENSE_URL,
        16: variant.family,
        17: style.name,
    }
    name_table = font["name"]
    name_table.names = []
    for name_id, value in entries.items():
        for platform_id, encoding_id, language_id in ((3, 1, 0x409), (0, 3, 0)):
            name_table.setName(value, name_id, platform_id, encoding_id, language_id)


def set_style_metadata(font: TTFont, style: StyleSpec) -> None:
    for tag in ("DSIG", "STAT", "fvar", "MVAR", "HVAR", "avar", "cvar", "VVAR"):
        if tag in font:
            del font[tag]

    os2 = font["OS/2"]
    head = font["head"]
    post = font["post"]
    os2.usWeightClass = style.weight
    fs_selection = 1 << 7  # USE_TYPO_METRICS
    if style.italic:
        fs_selection |= 1 << 0
    if style.weight == 700:
        fs_selection |= 1 << 5
    if not style.italic and style.weight != 700:
        fs_selection |= 1 << 6
    os2.fsSelection = fs_selection
    os2.fsType = 0
    os2.panose.bProportion = 9
    os2.xAvgCharWidth = CELL_WIDTH_UNITS
    head.macStyle = (1 if style.weight == 700 else 0) | (2 if style.italic else 0)
    head.fontRevision = float(VERSION)
    post.isFixedPitch = 1

    try:
        os2.recalcUnicodeRanges(font)
        os2.recalcCodePageRanges(font)
    except Exception as exc:
        print(f"  warning: could not recalculate OS/2 coverage ranges: {exc}", file=sys.stderr)
    os2.xAvgCharWidth = CELL_WIDTH_UNITS


def build_style(
    variant: VariantSpec,
    style: StyleSpec,
    prepared_cjk: Path,
    cjk_codepoints: set[int],
    staging_dir: Path,
) -> Path:
    base_path = SOURCE_DIR / "cascadia" / cascadia_file(variant, style)
    with TTFont(base_path, lazy=True) as base:
        base_codepoints = set(base.getBestCmap())
        base_glyphs = set(base.getGlyphOrder())
    allowed = set(base_codepoints) | {
        cp for cp in cjk_codepoints if cp not in base_codepoints and is_wide(cp)
    }
    merged = Merger().merge([str(base_path), str(prepared_cjk)])
    try:
        restrict_cmap(merged, allowed)
        cell_width, changed, wide = normalize_cjk_widths(merged, base_codepoints, base_glyphs)
        rewrite_names(merged, variant, style)
        set_style_metadata(merged, style)
        out_path = staging_dir / f"{postscript_name(variant, style)}.ttf"
        merged.save(out_path, reorderTables=True)
        print(
            f"Built {out_path.name}: {len(merged.getGlyphOrder())} glyphs, "
            f"{changed} normalized, {wide} double-width glyphs, cell={cell_width}"
        )
        return out_path
    finally:
        merged.close()


def finalize_family(staged: list[tuple[VariantSpec, StyleSpec, Path]], output_dir: Path) -> list[Path]:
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
    for _, _, path in staged:
        with TTFont(path, lazy=True) as font:
            win_ascent = max(win_ascent, font["OS/2"].usWinAscent)
            win_descent = max(win_descent, font["OS/2"].usWinDescent)

    outputs: list[Path] = []
    for variant, _, path in staged:
        with TTFont(path) as font:
            hhea = font["hhea"]
            os2 = font["OS/2"]
            hhea.ascent, hhea.descent, hhea.lineGap = ref_hhea
            os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = ref_typo
            os2.usWinAscent = win_ascent
            os2.usWinDescent = win_descent
            final_path = output_dir / path.name
            font.save(final_path, reorderTables=True)
            outputs.append(final_path)
    print(f"Finalized {len(outputs)} fonts into {output_dir}")
    return outputs


def shaped_signature(font_path: Path, text: str) -> list[tuple[int, int, int, int]] | None:
    try:
        import uharfbuzz as hb
    except ImportError:
        return None
    blob = hb.Blob.from_file_path(str(font_path))
    face = hb.Face(blob)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [
        (info.cluster, pos.x_advance, pos.x_offset, pos.y_offset)
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions)
    ]


def verify_font(path: Path, variant: VariantSpec, style: StyleSpec) -> dict:
    errors: list[str] = []
    base_path = SOURCE_DIR / "cascadia" / cascadia_file(variant, style)
    with TTFont(base_path, lazy=True) as base_font:
        base_codepoints = set(base_font.getBestCmap())
        base_features: set[str] = set()
        for tag in ("GSUB", "GPOS"):
            if tag in base_font:
                base_features.update(
                    fr.FeatureTag for fr in base_font[tag].table.FeatureList.FeatureRecord
                )

    with TTFont(path) as font:
        cmap = font.getBestCmap()
        upm = font["head"].unitsPerEm
        if upm != BASE_UPM:
            errors.append(f"UPM {upm} != {BASE_UPM}")

        def width(ch: str) -> int | None:
            glyph_name = cmap.get(ord(ch))
            return font["hmtx"].metrics[glyph_name][0] if glyph_name else None

        latin_chars = "Aai0{}[]()<>+-=;,_"
        latin = {ch: width(ch) for ch in latin_chars}
        wide_chars = variant.wide_samples + variant.wide_punctuation + "あ"
        cjk_wide = {ch: width(ch) for ch in wide_chars}
        if any(v != CELL_WIDTH_UNITS for v in latin.values()):
            errors.append(f"latin widths {latin}")
        if any(v != DOUBLE_CELL_UNITS for v in cjk_wide.values()):
            errors.append(f"CJK/fullwidth widths {cjk_wide}")
        for ch in "“”—…":
            if width(ch) != CELL_WIDTH_UNITS:
                errors.append(f"punctuation {ch!r} width {width(ch)}")

        leaked = [
            f"U+{cp:04X}"
            for cp in cmap
            if cp not in base_codepoints and not is_wide(cp)
        ]
        if leaked:
            errors.append(f"non-wide CJK-source codepoints in CMAP: {leaked[:8]}")

        cjk_count = sum(1 for cp in cmap if 0x4E00 <= cp <= 0x9FFF)
        kana_count = sum(1 for cp in cmap if 0x3040 <= cp <= 0x30FF)
        pua_count = sum(
            1
            for cp in cmap
            if 0xE000 <= cp <= 0xF8FF or 0xF0000 <= cp <= 0xFFFFD or 0x100000 <= cp <= 0x10FFFD
        )
        if cjk_count < 20000:
            errors.append(f"CJK ideograph coverage too small: {cjk_count}")
        if len(cmap) < variant.min_cmap:
            errors.append(f"cmap too small: {len(cmap)} < {variant.min_cmap}")
        if variant.is_nf and pua_count < 9000:
            errors.append(f"Nerd Font PUA glyph coverage too small: {pua_count}")

        features: set[str] = set()
        for tag in ("GSUB", "GPOS"):
            if tag in font:
                features.update(fr.FeatureTag for fr in font[tag].table.FeatureList.FeatureRecord)
        missing_features = sorted(base_features - features)
        if missing_features:
            errors.append(f"missing Cascadia OpenType feature(s): {missing_features}")
        if "calt" not in features:
            errors.append("missing OpenType feature calt")

        os2 = font["OS/2"]
        if os2.usWeightClass != style.weight:
            errors.append(f"weight class {os2.usWeightClass} != {style.weight}")
        if getattr(os2, "fsType", 0) != 0:
            errors.append(f"fsType {os2.fsType} != 0")
        if not font["post"].isFixedPitch:
            errors.append("post.isFixedPitch is not set")

        names: dict[int, str] = {}
        for record in font["name"].names:
            if record.platformID == 3 and record.langID == 0x409:
                names[record.nameID] = record.toUnicode()
        legacy_family, legacy_style = legacy_names(variant, style)
        expected_names = {
            1: legacy_family,
            2: legacy_style,
            6: postscript_name(variant, style),
            16: variant.family,
            17: style.name,
        }
        for name_id, expected in expected_names.items():
            if names.get(name_id) != expected:
                errors.append(f"nameID {name_id}: {names.get(name_id)!r} != {expected!r}")

        shaping_matches = None
        samples = ("a -> b", "x != y", "a === b")
        shaped_pairs = [(shaped_signature(base_path, s), shaped_signature(path, s)) for s in samples]
        if all(base is not None for base, _ in shaped_pairs):
            shaping_matches = all(base == ours for base, ours in shaped_pairs)
            if not shaping_matches:
                errors.append(f"OpenType shaping differs from Cascadia for {samples}")

        result = {
            "variant": variant.code,
            "style": style.name,
            "family": variant.family,
            "file": path.name,
            "bytes": path.stat().st_size,
            "glyphs": len(font.getGlyphOrder()),
            "cmap": len(cmap),
            "cjk_unified": cjk_count,
            "kana": kana_count,
            "pua": pua_count,
            "cjk_wght": variant.cjk_weights[style.cjk_key],
            "latin_width": CELL_WIDTH_UNITS,
            "cjk_width": DOUBLE_CELL_UNITS,
            "shaping_matches_cascadia": shaping_matches,
            "legacy_family": names.get(1),
            "subfamily": names.get(2),
            "typographic_family": names.get(16),
            "typographic_subfamily": names.get(17),
        }
        if errors:
            raise AssertionError(f"{path.name}: " + "; ".join(errors))
        result["ok"] = True
        return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", help="Comma-separated styles, e.g. Regular,Bold,Italic")
    parser.add_argument("--variants", default="SC,TC,SCNF,TCNF", help="Comma-separated variants: SC,TC,SCNF,TCNF")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()

    logging.getLogger("fontTools").setLevel(logging.ERROR)
    wanted_styles = parse_only(args.only)
    variants = parse_variants(args.variants)
    styles = tuple(style for style in STYLES if wanted_styles is None or style_key(style.name) in wanted_styles)
    if not styles:
        raise SystemExit("No styles selected")
    combos = [(variant, style) for variant in variants for style in styles]
    check_sources(combos)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    started = time.time()
    with tempfile.TemporaryDirectory(prefix=".cascadia-round-", dir=ROOT) as tmp:
        temp = Path(tmp)
        prepared: dict[tuple[str, int], tuple[Path, set[int]]] = {}
        for variant, style in combos:
            weight = variant.cjk_weights[style.cjk_key]
            key = (variant.cjk_file, weight)
            if key in prepared:
                continue
            out = temp / f"cjk-{variant.cjk_dir}-{style.cjk_key}.ttf"
            print(f"Preparing CJK source: {variant.cjk_dir}/{variant.cjk_file} @ wght={weight}")
            prepare_cjk_source(SOURCE_DIR / variant.cjk_dir / variant.cjk_file, out, weight)
            with TTFont(out, lazy=True) as cjk_font:
                codepoints = set(cjk_font.getBestCmap())
            prepared[key] = (out, codepoints)

        staged: list[tuple[VariantSpec, StyleSpec, Path]] = []
        for variant, style in combos:
            prepared_path, cjk_codepoints = prepared[(variant.cjk_file, variant.cjk_weights[style.cjk_key])]
            path = build_style(variant, style, prepared_path, cjk_codepoints, temp)
            staged.append((variant, style, path))

        outputs = finalize_family(staged, args.output_dir)
        results = [verify_font(path, variant, style) for variant, style, path in staged]

    print(f"Built {len(outputs)} fonts in {time.time() - started:.1f}s")
    summary = {
        "project": PROJECT,
        "version": VERSION,
        "variants": [variant.code for variant in variants],
        "fonts": results,
    }
    summary_path = args.output_dir / "build-info.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for item in results:
        print(
            f"OK {item['file']}: {item['bytes'] / 1048576:.1f} MiB; {item['glyphs']} glyphs; "
            f"{item['cjk_unified']} CJK; cmap={item['cmap']}; Latin {item['latin_width']} / CJK {item['cjk_width']}; "
            f"shaping matches Cascadia={item['shaping_matches_cascadia']}"
        )


if __name__ == "__main__":
    main()
