from __future__ import annotations

import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
FG, MUTED, BLUE, GREEN = "#e6edf3", "#8b949e", "#58a6ff", "#7ee787"


def cells(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(ch) in {"W", "F"} else 1 for ch in text)


def load_cmap(path: Path) -> set[int]:
    with TTFont(path, lazy=True) as table:
        return set(table.getBestCmap())


def render_specimen(cmaps: dict[Path, set[int]]) -> None:
    paths = {
        style: DIST / f"CascadiaRoundSC-{style}.ttf"
        for style in ("Regular", "SemiBold", "Bold", "Italic")
    }
    width, height = 1600, 1700
    img = Image.new("RGB", (width, height), "#0d1117")
    draw = ImageDraw.Draw(img)

    def font(style: str, size: int) -> ImageFont.FreeTypeFont:
        return ImageFont.truetype(str(paths[style]), size)

    def text(xy: tuple[int, int], value: str, face: ImageFont.FreeTypeFont, fill: str, style: str = "Regular") -> None:
        missing = sorted({ch for ch in value if ord(ch) not in cmaps[paths[style]]})
        if missing:
            raise SystemExit(f"{paths[style].name} lacks glyph(s): {missing!r} in {value!r}")
        draw.text(xy, value, font=face, fill=fill)

    f_title = font("Bold", 54)
    f_sub = font("Regular", 24)
    f_label = font("Regular", 24)
    f_reg = font("Regular", 34)
    f_semi = font("SemiBold", 34)
    f_bold = font("Bold", 34)
    f_italic = font("Italic", 34)

    y = 40
    text((48, y), "Cascadia Round SC", f_title, FG, "Bold")
    y += 78
    text((48, y), "Cascadia Code Latin  ×  WenYuan Rounded SC  ·  strict 2:1", f_sub, MUTED)
    y += 58
    draw.line([(48, y), (width - 48, y)], fill="#30363d", width=2)
    y += 26

    text((48, y), "Regular", f_label, MUTED)
    y += 34
    text((48, y), 'fn main() { let answer = 0xDEAD_BEEF; println!("你好，世界！"); }', f_reg, FG)
    y += 48
    text((48, y), "天地玄黄，宇宙洪荒。日月盈昃，辰宿列张。编程让表达更清晰。", f_reg, FG)
    y += 60
    text((48, y), "SemiBold", f_label, MUTED)
    y += 34
    text((48, y), "The quick brown fox jumps over the lazy dog. 中英文混排：严格保持 2:1 宽度。", f_semi, FG, "SemiBold")
    y += 60
    text((48, y), "Bold", f_label, MUTED)
    y += 34
    text((48, y), "Bold 粗体示例：重要注释与关键字同样清晰可读。", f_bold, FG, "Bold")
    y += 60
    text((48, y), "Italic", f_label, MUTED)
    y += 34
    text((48, y), "Italic comment: Cascadia 的斜体英文 + 中文正体，注释风格保持不变。", f_italic, FG, "Italic")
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
    text((48, y), "Monospace table: every row is padded by character cells, all column rules align", f_label, MUTED)
    y += 34
    for line in table_lines:
        text((48, y), line, f_reg, GREEN if line == border else FG)
        y += 42

    y += 20
    text((48, y), "2:1 check: each cell = 2 Latin cells = 1 Hanzi", f_label, MUTED)
    y += 34
    proof = [
        "+--+--+--+--+--+--+--+--+--+--+",
        "|AA|BB|CC|DD|EE|FF|GG|HH|II|JJ|",
        "|中|文|混|排|对|齐|测|试|验|证|",
        "+--+--+--+--+--+--+--+--+--+--+",
    ]
    assert all(cells(line) == cells(proof[0]) for line in proof)
    for line in proof:
        text((48, y), line, f_reg, GREEN if line.startswith("+") else FG)
        y += 42

    y += 14
    text((48, y), "“->” “!=” “===” 等 Cascadia 编程连字在编辑器中保留（fontLigatures 开启时）。", f_reg, FG)
    y += 52
    draw.line([(48, y), (width - 48, y)], fill="#30363d", width=2)
    y += 18
    footer = "Cascadia Round SC v1.001  ·  Cascadia Code 2407.024  ·  WenYuan Rounded SC 1.110  ·  OFL-1.1"
    f_footer = font("Regular", 20)
    missing = sorted({ch for ch in footer if ord(ch) not in cmaps[paths["Regular"]]})
    if missing:
        raise SystemExit(f"footer lacks glyph(s): {missing!r}")
    if draw.textlength(footer, font=f_footer) > width - 96:
        raise SystemExit("footer too wide")
    draw.text((48, y), footer, font=f_footer, fill=MUTED)

    out = ROOT / "preview" / "specimen.png"
    out.parent.mkdir(exist_ok=True)
    final_height = min(height, y + 50)
    if y + 50 > height:
        raise SystemExit(f"specimen needs height {y + 50} > {height}")
    img.crop((0, 0, width, final_height)).save(out)
    print(f"Wrote {out.relative_to(ROOT)} ({width}x{final_height})")


def render_grid(cmaps: dict[Path, set[int]]) -> None:
    """Maple Mono style 2:1 grid: 14 columns; each cell holds 2 Latin cells or 1 CJK glyph."""
    path = DIST / "CascadiaRoundSC-Regular.ttf"
    cmap = cmaps[path]
    width, height = 917, 444
    bg, text_color, bar_color = (30, 30, 31), (203, 213, 225), (184, 215, 249)
    img = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(str(path), 36)

    rows = [
        ["Go", "od", " t", "yp", "og", "ra", "ph", "y ", "re", "ad", "s ", "ea", "si", "ly"],
        list("优美的字体让阅读变得更加轻松"),
        list("中文与英文严格保持二比一等宽"),
        list("あいうえおかきくけこさしすせ"),
        list("アイウエオカキクケコサシスセ"),
        ["1!", "2@", "3#", "4$", "5%", "6^", "7&", "8*", "9(", "0)", "_+", "{}", "[]", ";:"],
    ]
    for row in rows:
        if len(row) != 14:
            raise SystemExit(f"grid row must have 14 cells: {row!r}")
        for chunk in row:
            missing = sorted({ch for ch in chunk if ord(ch) not in cmap})
            if missing:
                raise SystemExit(f"grid preview lacks glyph(s): {missing!r} in {row!r}")

    bar_centers = [53 + i * (859 - 53) / 14 for i in range(15)]
    row_tops = [69, 125, 184, 242, 300, 357]
    for top in row_tops:
        for cx in bar_centers:
            draw.rectangle([round(cx) - 1, top, round(cx) + 1, top + 34], fill=bar_color)
    for top, row in zip(row_tops, rows):
        for index, chunk in enumerate(row):
            cell_left = bar_centers[index]
            cell_right = bar_centers[index + 1]
            center = (cell_left + cell_right) / 2
            chunk_width = font.getlength(chunk)
            draw.text((center - chunk_width / 2, top - 3), chunk, font=font, fill=text_color)

    out = ROOT / "preview" / "2-1.png"
    out.parent.mkdir(exist_ok=True)
    img.save(out)
    print(f"Wrote {out.relative_to(ROOT)} ({width}x{height})")


def main() -> None:
    cmaps = {
        path: load_cmap(path)
        for path in DIST.glob("CascadiaRoundSC-*.ttf")
    }
    needed = ["Regular", "SemiBold", "Bold", "Italic"]
    for style in needed:
        if DIST / f"CascadiaRoundSC-{style}.ttf" not in cmaps:
            raise SystemExit(f"Missing built font CascadiaRoundSC-{style}.ttf; run scripts/build_font.py first")
    render_specimen(cmaps)
    render_grid(cmaps)


if __name__ == "__main__":
    main()
