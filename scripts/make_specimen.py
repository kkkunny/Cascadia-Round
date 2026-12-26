from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import unicodedata

ROOT = Path('/home/kkkunny/.dsh/workspace/default/cascadia-round-cn')
DIST = ROOT / 'dist'
W, H = 1600, 1250
img = Image.new('RGB', (W, H), '#0d1117')
d = ImageDraw.Draw(img)
fg, muted, blue, green, orange = '#e6edf3', '#8b949e', '#58a6ff', '#7ee787', '#f0883e'
def font(style, size):
    return ImageFont.truetype(str(DIST / f'CascadiaRoundCN-{style}.ttf'), size)

f_reg = font('Regular', 34)
f_semi = font('SemiBold', 34)
f_bold = font('Bold', 34)
f_italic = font('Italic', 34)
f_small = font('Regular', 24)
f_h1 = font('Bold', 54)

y = 40
d.text((48, y), 'Cascadia Round CN', font=f_h1, fill=fg)
y += 78
d.text((48, y), 'Cascadia Code Latin  ×  Maple Mono CN (Resource Han Rounded)  ·  strict 2:1', font=f_small, fill=muted)
y += 66
d.line([(48, y), (W-48, y)], fill='#30363d', width=2)
y += 28
d.text((48, y), 'Regular', font=f_small, fill=blue)
y += 38
d.text((48, y), 'fn main() { let answer = 0xDEAD_BEEF; println!("你好，世界！"); }', font=f_reg, fill=fg)
y += 52
d.text((48, y), '天地玄黄，宇宙洪荒。日月盈昃，辰宿列张。编程让表达更清晰。', font=f_reg, fill=fg)
y += 68
d.text((48, y), 'SemiBold', font=f_small, fill=blue)
y += 38
d.text((48, y), 'The quick brown fox jumps over the lazy dog. 中英文混排：严格保持 2:1 宽度。', font=f_semi, fill=fg)
y += 68
d.text((48, y), 'Bold', font=f_small, fill=blue)
y += 38
d.text((48, y), 'Bold 粗体示例：重要注释与关键字同样清晰可读。', font=f_bold, fill=fg)
y += 68
d.text((48, y), 'Italic', font=f_small, fill=blue)
y += 38
d.text((48, y), 'Italic comment: Cascadia 的斜体英文 + 中文正体，注释风格保持不变。', font=f_italic, fill=fg)
y += 80
# grid table using East Asian Width cell counts
rows = [
    ['id', 'name', 'description'],
    ['001', 'alpha', '中英文混排测试'],
    ['002', 'beta', '严格 2:1 对齐'],
    ['003', 'gamma', '圆体中文，清晰锐利'],
]
def cells(s):
    return sum(2 if unicodedata.east_asian_width(ch) in ('W','F') else 1 for ch in s)
widths = [max(cells(r[i]) for r in rows) + 2 for i in range(3)]
def fmt(row):
    parts = []
    for i, c in enumerate(row):
        pad = widths[i] - cells(c)
        parts.append(' ' + c + ' ' * pad)
    return '|' + '|'.join(parts) + '|'
border = '+' + '+'.join('-' * w for w in widths) + '+'
lines = [border, fmt(rows[0]), border] + [fmt(r) for r in rows[1:]] + [border]
y += 4
d.text((48, y), 'Cell-grid table (columns built from character cell widths)', font=f_small, fill=muted)
y += 36
for line in lines:
    fill = green if line == border else fg
    d.text((48, y), line, font=f_reg, fill=fill)
    y += 44
y += 16
d.text((48, y), '“->” “!=” “===” 等 Cascadia 编程连字在编辑器中保留（fontLigatures 开启时）。', font=f_reg, fill=fg)
y += 54
d.line([(48, y), (W-48, y)], fill='#30363d', width=2)
y += 20
d.text((48, y), 'Cascadia Round CN v1.000  ·  Cascadia Code 2407.024 + Maple Mono CN 7.900  ·  OFL-1.1', font=f_small, fill=muted)
out = ROOT / 'preview' / 'specimen.png'
out.parent.mkdir(exist_ok=True)
img.save(out)
print(out)
# report actual advance lengths at 34 px
print('getlength A', f_reg.getlength('A'), 'getlength 中', f_reg.getlength('中'), 'ratio', f_reg.getlength('中')/f_reg.getlength('A'))
print('table widths', widths)
for line in lines: print(len(line), cells(line), line)
