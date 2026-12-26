from __future__ import annotations

import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
FG, MUTED, BLUE, GREEN = "#e6edf3", "#8b949e", "#58a6ff", "#7ee787"


def cells(text: str) -> int:
    """Display width in monospace cells (East Asian wide/fullwidth = 2)."""
    return sum(2 if unicodedata.east_asian_width(ch) in {"W", "F"} else 1 for ch in text)


def main() -> None:
    width, height = 1600, 1480
    img = Image.new("RGB", (width, height), "#0d1117")
    draw = ImageDraw.Draw(img)

    def font(style: str, size: int) -> ImageFont.FreeTypeFont:
        return ImageFont.truetype(str(DIST / f"CascadiaRoundCN-{style}.ttf"), size)

    f_reg = font("Regular", 34)
    f_semi = font("SemiBold", 34)
    f_bold = font("Bold", 34)
    f_italic = font("Italic", 34)
    f_small = font("Regular", 24)
    f_h1 = font("Bold", 54)

    y = 40
    draw.text((48, y), "Cascadia Round CN", font=f_h1, fill=FG)
    y += 78
    draw.text(
        (48, y),
        "Cascadia Code Latin  ×  Maple Mono CN (Resource Han Rounded)  ·  strict 2:1",
        font=f_small,
        fill=MUTED,
    )
    y += 66
    draw.line([(48, y), (width - 48, y)], fill="#30363d", width=2)
    y += 28

    draw.text((48, y), "Regular", font=f_small, fill=BLUE)
    y += 38
    draw.text(
        (48, y),
        'fn main() { let answer = 0xDEAD_BEEF; println!("你好，世界！"); }',
        font=f_reg,
        fill=FG,
    )
    y += 52
    draw.text((48, y), "天地玄黄，宇宙洪荒。日月盈昃，辰宿列张。编程让表达更清晰。", font=f_reg, fill=FG)
    y += 68

    draw.text((48, y), "SemiBold", font=f_small, fill=BLUE)
    y += 38
    draw.text(
        (48, y),
        "The quick brown fox jumps over the lazy dog. 中英文混排：严格保持 2:1 宽度。",
        font=f_semi,
        fill=FG,
    )
    y += 68

    draw.text((48, y), "Bold", font=f_small, fill=BLUE)
    y += 38
    draw.text((48, y), "Bold 粗体示例：重要注释与关键字同样清晰可读。", font=f_bold, fill=FG)
    y += 68

    draw.text((48, y), "Italic", font=f_small, fill=BLUE)
    y += 38
    draw.text(
        (48, y),
        "Italic comment: Cascadia 的斜体英文 + 中文正体，注释风格保持不变。",
        font=f_italic,
        fill=FG,
    )
    y += 76

    # Table: every row is laid out on the same monospace cell grid.
    # ASCII = 1 cell, wide/fullwidth = 2 cells.  Each column block is exactly
    # `width` cells wide, including one space of padding on both sides.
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

    draw.text((48, y), "等宽表格：字符格对齐，竖线全部落在同一列", font=f_small, fill=MUTED)
    y += 36
    for line in table_lines:
        draw.text((48, y), line, font=f_reg, fill=GREEN if line == border else FG)
        y += 44

    y += 20
    draw.text((48, y), "2:1 对齐验证：每一格两个英文字符 = 一个汉字", font=f_small, fill=MUTED)
    y += 36
    proof_lines = [
        "+--+--+--+--+--+--+--+--+--+--+",
        "|AA|BB|CC|DD|EE|FF|GG|HH|II|JJ|",
        "|中|文|混|排|对|齐|测|试|验|证|",
        "+--+--+--+--+--+--+--+--+--+--+",
    ]
    assert all(cells(line) == cells(proof_lines[0]) for line in proof_lines)
    for line in proof_lines:
        draw.text((48, y), line, font=f_reg, fill=GREEN if line.startswith("+") else FG)
        y += 42

    y += 16
    draw.text(
        (48, y),
        "“->” “!=” “===” 等 Cascadia 编程连字在编辑器中保留（fontLigatures 开启时）。",
        font=f_reg,
        fill=FG,
    )
    y += 54
    draw.line([(48, y), (width - 48, y)], fill="#30363d", width=2)
    y += 20
    draw.text(
        (48, y),
        "Cascadia Round CN v1.000  ·  Cascadia Code 2407.024 + Maple Mono CN 7.900  ·  OFL-1.1",
        font=f_small,
        fill=MUTED,
    )

    out = ROOT / "preview" / "specimen.png"
    out.parent.mkdir(exist_ok=True)
    img.save(out)
    print(f"Wrote {out.relative_to(ROOT)} ({width}x{height}), final text baseline y={y}")
    print("cell grid check:", "OK")


if __name__ == "__main__":
    main()
