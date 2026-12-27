from __future__ import annotations

import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
WIDTH = 1600
HEIGHT = 1900
FG, MUTED, BLUE, GREEN = "#e6edf3", "#8b949e", "#58a6ff", "#7ee787"


def cells(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(ch) in {"W", "F"} else 1 for ch in text)


def main() -> None:
    font_paths = {
        (variant, style): DIST / f"CascadiaRound{variant}-{style}.ttf"
        for variant in ("SC", "TC")
        for style in ("Regular", "SemiBold", "Bold", "Italic")
    }
    for path in font_paths.values():
        if not path.is_file():
            raise SystemExit(f"Missing built font: {path}; run scripts/build_font.py first")

    cmaps: dict[Path, set[int]] = {}

    def check_text(variant: str, style: str, text: str) -> None:
        path = font_paths[(variant, style)]
        if path not in cmaps:
            with TTFont(path, lazy=True) as table:
                cmaps[path] = set(table.getBestCmap())
        missing = sorted({ch for ch in text if ord(ch) not in cmaps[path]})
        if missing:
            raise SystemExit(f"{path.name} lacks glyph(s): {missing!r} in {text!r}")

    img = Image.new("RGB", (WIDTH, HEIGHT), "#0d1117")
    draw = ImageDraw.Draw(img)

    def font(variant: str, style: str, size: int) -> ImageFont.FreeTypeFont:
        return ImageFont.truetype(str(font_paths[(variant, style)]), size)

    f_title = font("SC", "Bold", 54)
    f_sub = font("SC", "Regular", 24)
    f_section = font("SC", "SemiBold", 30)
    f_section_tc = font("TC", "SemiBold", 30)
    f_label = font("SC", "Regular", 24)
    f_sc_reg = font("SC", "Regular", 34)
    f_sc_semi = font("SC", "SemiBold", 34)
    f_sc_bold = font("SC", "Bold", 34)
    f_sc_italic = font("SC", "Italic", 34)
    f_tc_reg = font("TC", "Regular", 34)
    f_tc_bold = font("TC", "Bold", 34)
    f_footer = font("SC", "Regular", 20)

    def text(variant: str, style: str, xy: tuple[int, int], value: str, face: ImageFont.FreeTypeFont, fill: str) -> None:
        check_text(variant, style, value)
        draw.text(xy, value, font=face, fill=fill)

    y = 40
    text("SC", "Bold", (48, y), "Cascadia Round SC / TC", f_title, FG)
    y += 78
    text(
        "SC", "Regular", (48, y),
        "Cascadia Code Latin  ×  WenYuan Rounded SC / Chiron GoRound TC  ·  strict 2:1",
        f_sub, MUTED,
    )
    y += 58
    draw.line([(48, y), (WIDTH - 48, y)], fill="#30363d", width=2)
    y += 26

    text("SC", "SemiBold", (48, y), "SC · 简体中文 · WenYuan Rounded SC", f_section, BLUE)
    y += 46
    text("SC", "Regular", (48, y), "Regular", f_label, MUTED)
    y += 34
    text("SC", "Regular", (48, y), 'fn main() { let answer = 0xDEAD_BEEF; println!("你好，世界！"); }', f_sc_reg, FG)
    y += 48
    text("SC", "Regular", (48, y), "天地玄黄，宇宙洪荒。日月盈昃，辰宿列张。编程让表达更清晰。", f_sc_reg, FG)
    y += 60
    text("SC", "SemiBold", (48, y), "SemiBold", f_label, MUTED)
    y += 34
    text("SC", "SemiBold", (48, y), "The quick brown fox jumps over the lazy dog. 中英文混排：严格保持 2:1 宽度。", f_sc_semi, FG)
    y += 60
    text("SC", "Bold", (48, y), "Bold", f_label, MUTED)
    y += 34
    text("SC", "Bold", (48, y), "Bold 粗体示例：重要注释与关键字同样清晰可读。", f_sc_bold, FG)
    y += 60
    text("SC", "Italic", (48, y), "Italic", f_label, MUTED)
    y += 34
    text("SC", "Italic", (48, y), "Italic comment: Cascadia 的斜体英文 + 中文正体，注释风格保持不变。", f_sc_italic, FG)
    y += 62

    rows = [
        ["id", "name", "说明"],
        ["001", "alpha", "中英文混排测试"],
        ["002", "beta", "严格对齐测试"],
        ["003", "gamma", "圆体中文，清晰锐利"],
    ]
    col_widths = [max(cells(row[i]) for row in rows) + 2 for i in range(3)]

    def format_row(row: list[str]) -> str:
        return (
            "|"
            + "|".join(
                " " + cell + " " * (col_widths[i] - 1 - cells(cell))
                for i, cell in enumerate(row)
            )
            + "|"
        )

    border = "+" + "+".join("-" * w for w in col_widths) + "+"
    table_lines = [border, format_row(rows[0]), border]
    table_lines += [format_row(row) for row in rows[1:]]
    table_lines.append(border)
    assert all(cells(line) == cells(border) for line in table_lines)
    text("SC", "Regular", (48, y), "Monospace table: every row is padded by character cells, all column rules align", f_label, MUTED)
    y += 34
    for line in table_lines:
        text("SC", "Regular", (48, y), line, f_sc_reg, GREEN if line == border else FG)
        y += 42

    y += 22

    text("TC", "SemiBold", (48, y), "TC · 繁體中文 · Chiron GoRound TC", f_section_tc, BLUE)
    y += 46
    text("SC", "Regular", (48, y), "Regular", f_label, MUTED)
    y += 34
    text("TC", "Regular", (48, y), 'fn main() { let greeting = "你好，世界！"; } // 繁體中文測試', f_tc_reg, FG)
    y += 48
    text("TC", "Regular", (48, y), "繁體中文測試：嚴格對齊、圓潤清晰。程式碼與中文混排。", f_tc_reg, FG)
    y += 60
    text("SC", "Regular", (48, y), "Bold", f_label, MUTED)
    y += 34
    text("TC", "Bold", (48, y), "Bold 粗體示例：繁體中文與英文混排，嚴格保持 2:1。", f_tc_bold, FG)
    y += 64

    text("SC", "Regular", (48, y), "2:1 check · SC: each cell = 2 Latin cells = 1 Hanzi", f_label, MUTED)
    text("TC", "Regular", (850, y), "2:1 check · TC", f_label, MUTED)
    y += 34
    sc_proof = [
        "+--+--+--+--+--+--+--+--+--+--+",
        "|AA|BB|CC|DD|EE|FF|GG|HH|II|JJ|",
        "|中|文|混|排|对|齐|测|试|验|证|",
        "+--+--+--+--+--+--+--+--+--+--+",
    ]
    tc_proof = [
        "+--+--+--+--+--+--+--+--+--+--+",
        "|AA|BB|CC|DD|EE|FF|GG|HH|II|JJ|",
        "|繁|體|中|文|測|試|嚴|格|對|齊|",
        "+--+--+--+--+--+--+--+--+--+--+",
    ]
    for lines in (sc_proof, tc_proof):
        assert all(cells(line) == cells(lines[0]) for line in lines)
    for i in range(4):
        text("SC", "Regular", (48, y + i * 42), sc_proof[i], f_sc_reg, GREEN if sc_proof[i].startswith("+") else FG)
        text("TC", "Regular", (850, y + i * 42), tc_proof[i], f_tc_reg, GREEN if tc_proof[i].startswith("+") else FG)
    y += 4 * 42 + 14

    text("SC", "Regular", (48, y), "“->” “!=” “===” 等 Cascadia 编程连字在编辑器中保留（fontLigatures 开启时）。", f_sc_reg, FG)
    y += 52
    draw.line([(48, y), (WIDTH - 48, y)], fill="#30363d", width=2)
    y += 18
    footer_text = (
        "Cascadia Round SC / TC v1.001  ·  Cascadia Code 2407.024  ·  "
        "WenYuan Rounded SC 1.110  ·  Chiron GoRound TC 1.012  ·  OFL-1.1"
    )
    check_text("SC", "Regular", footer_text)
    footer_width = draw.textlength(footer_text, font=f_footer)
    if footer_width > WIDTH - 96:
        raise SystemExit(f"footer too wide: {footer_width:.1f}px")
    draw.text((48, y), footer_text, font=f_footer, fill=MUTED)

    out = ROOT / "preview" / "specimen.png"
    out.parent.mkdir(exist_ok=True)
    final_height = min(HEIGHT, y + 50)
    if y + 50 > HEIGHT:
        print(f"warning: content needs height {y + 50} > {HEIGHT}")
    img.crop((0, 0, WIDTH, final_height)).save(out)
    print(f"Wrote {out.relative_to(ROOT)} ({WIDTH}x{final_height}), final text baseline y={y}")


if __name__ == "__main__":
    main()
