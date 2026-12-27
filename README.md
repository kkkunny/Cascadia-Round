# Cascadia Round SC / TC

[![Build fonts](https://github.com/kkkunny/Cascadia-Round-CN/actions/workflows/build.yml/badge.svg)](https://github.com/kkkunny/Cascadia-Round-CN/actions/workflows/build.yml)
[![Latest release](https://img.shields.io/github/v/release/kkkunny/Cascadia-Round-CN)](https://github.com/kkkunny/Cascadia-Round-CN/releases/latest)
[![License: OFL 1.1](https://img.shields.io/badge/license-OFL--1.1-blue.svg)](LICENSE)

**Cascadia Code × 文渊圆体 / 昭源環方** —— 保留 Cascadia Code 的拉丁字母、符号和编程连字，中文使用圆体字形，中英文宽度严格保持 **2:1** 的等宽编程字体。

- **SC（简体中文）**：`Cascadia Round SC`，中文来自 [WenYuanFonts](https://github.com/takushun-wu/WenYuanFonts) 的文渊圆体 WenYuan Rounded SC 1.110
- **TC（繁體中文）**：`Cascadia Round TC`，中文/东亚字形来自 [Chiron GoRound TC](https://github.com/chiron-fonts/chiron-go-round-tc)（昭源環方）1.012
- 两个变体各有 6 个字重：Regular、Italic、SemiBold、SemiBold Italic、Bold、Bold Italic

![specimen](preview/specimen.png)

## 下载与安装

前往 [Releases](https://github.com/kkkunny/Cascadia-Round-CN/releases/latest) 下载带版本号的组合压缩包，例如 `CascadiaRound-1.001.zip`。

**每个版本的 Release 只附带一个组合压缩包，压缩包内只有 12 个 TTF 字体文件（SC / TC 各 6 个），不含 README、LICENSE 或其他文件。** 不再单独提供每个字重的 TTF 附件。

按使用场景安装其中一组即可：

- 简体中文：`CascadiaRoundSC-*.ttf`，在编辑器里选择字体家族 `Cascadia Round SC`
- 繁體中文：`CascadiaRoundTC-*.ttf`，在编辑器里选择字体家族 `Cascadia Round TC`

### Windows

解压后选中所用变体的 6 个 `.ttf` 文件，右键 → **为所有用户安装**（或双击安装），然后重启编辑器。

### macOS / Linux

```bash
# macOS（安装 SC；TC 改为 CascadiaRoundTC-*.ttf）
mkdir -p ~/Library/Fonts
cp CascadiaRoundSC-*.ttf ~/Library/Fonts/

# Linux
mkdir -p ~/.local/share/fonts
cp CascadiaRoundSC-*.ttf ~/.local/share/fonts/
fc-cache -f
```

### VS Code

```json
{
  "editor.fontFamily": "'Cascadia Round SC'",
  "editor.fontLigatures": true
}
```

繁體中文环境把字体家族改成 `'Cascadia Round TC'`。

### Windows Terminal

```json
{
  "profiles": {
    "defaults": {
      "font": { "face": "Cascadia Round SC" }
    }
  }
}
```

### WezTerm

```lua
config.font = wezterm.font_with_fallback { 'Cascadia Round SC' }
```

## 变体与字重

| 变体 | 字体家族 | 拉丁字母/符号/连字 | 中文与东亚字形 | 字重数 |
| --- | --- | --- | --- | --- |
| SC | `Cascadia Round SC` | Cascadia Code 2407.024 | WenYuan Rounded SC 1.110（文渊圆体） | 6 |
| TC | `Cascadia Round TC` | Cascadia Code 2407.024 | Chiron GoRound TC 1.012（昭源環方） | 6 |

每个变体的字体文件为：`CascadiaRoundSC-Regular.ttf`、`-Italic`、`-SemiBold`、`-SemiBoldItalic`、`-Bold`、`-BoldItalic`（TC 把 `SC` 换成 `TC`）。

斜体字重的拉丁字母是 Cascadia 的真斜体，中文保持正体；Regular/Bold/Italic/Bold Italic 组成标准 RIBBI 家族，SemiBold 采用 OpenType typographic family 命名（传统应用里显示为 `Cascadia Round SC SemiBold` / `Cascadia Round TC SemiBold`）。

### 为什么 TC 不使用 WenYuanFonts

WenYuanFonts 只提供简体中文（SC）版本：它移除了原版思源字体的多地区字形支持，采用中国大陆字形标准，不提供繁体标准字形。因此：

- SC 使用 WenYuan Rounded SC；
- TC 使用 Chiron GoRound TC（昭源環方），与 Maple Mono V8 的 TC 搭配一致。

## 为什么需要它

| 项目 | 单位宽度 | 相对于 2048 UPM |
| --- | --- | --- |
| Cascadia Code 拉丁字符 | 1200 / 2048 em | 0.5859375 em |
| 普通中文字体汉字 | 1 em | 1.0 em（与 Cascadia 搭配只有约 1.71:1） |
| **Cascadia Round SC / TC 汉字** | **2400 / 2048 em** | **1.171875 em = 2 × 0.5859375 em** |

原版 Cascadia Code 的拉丁宽度是 0.586em，和任何标准 1em 的中文字体一起用都只有约 1.71:1，表格、ASCII 图和代码注释里的中文列会错位。本项目把每个全角字形（包括汉字、假名、谚文和全角标点）的 advance 设为 2400、字形居中，让「两个英文格 = 一个汉字格」严格成立；拉丁部分的字形与 1200 格宽完全保持 Cascadia Code 原样。

## 字符覆盖与验证结果

以下为 Regular 字重的实测结果（每个字重构建时都会重新断言，结果写入构建产物 `dist/build-info.json`）：

| 变体 | glyphs | cmap 码位 | CJK 统一表意文字 | 假名 | 谚文 | 文件大小（Regular） |
| --- | --- | --- | --- | --- | --- | --- |
| SC | 39,516 | 34,139 | 20,992 | 184 | 0 | 约 18.4 MiB |
| TC | 55,141 | 47,467 | 20,992 | 189 | 11,172 | 约 24.0 MiB |

- 两个变体的 GB2312（6,763/6,763）、GBK（20,902/20,902）、Big5（13,061/13,061）汉字覆盖率均为 100%。
- 拉丁字母、数字、符号与编程连字来自 Cascadia Code 2407.024；每个字重保留对应 Cascadia 源字重的 GSUB/GPOS 特性（`calt`、`rlig`、`ss02`、`ss19`、`ss20`、`zero`，斜体另有 `ss01`/`ss03`/`salt` 等）。用 HarfBuzz 对 `a -> b`、`x != y`、`a === b` 做 shaping，结果与对应 Cascadia Code 源字体一致。
- 中文全角标点（`，。、！？：；（）「」【】` 等，东亚宽度 W/F）使用中文字形并占 2 格；`“” — …` 这类东亚宽度 Ambiguous 的字符沿用 Cascadia 的 1 格字形——与之前的实现保持一致。
- 行高指标取 Cascadia Code Regular（`hhea`/`sTypo` 1900/-480/0，`usWin` 2226/614），所有 12 个字体统一。

### 已知取舍

- **只并入东亚宽/全角（Unicode EAW W/F）的中文字形**。WenYuanFonts / Chiron GoRound TC 中独有的非宽字符（如 ①、部分拉丁扩展、部分西里尔扩展等）不会并入本字体；这些字符会回退到系统字体，无法继续保证 2:1。
- 中文字形来自上游的 **unhinted** 静态 TTF（UPM 1000 放大到 2048 后清除指令）；拉丁部分保留 Cascadia 的 TrueType hinting。低分辨率 Windows 屏幕上的中文小字边缘可能略逊于带 hinting 的版本。
- 没有内置 Nerd Fonts 图标。
- 缺少的字形会回退到系统字体，这些字符无法保证 2:1 对齐；SC 不含谚文，TC 含 11,172 个谚文。
- 斜体字重只有拉丁字母倾斜，中文保持正体。
- 字体家族已改名为 `Cascadia Round SC` / `Cascadia Round TC`，未使用任何上游的 OFL 保留字体名。

## 从源码构建

需要 Python 3.10+（CI 使用 3.13）和访问 GitHub 下载源码的网络。测试环境：Python 3.13、fontTools 4.69.1、uharfbuzz 0.57.0（仅验证用）、Pillow 12.3.0（仅生成预览图）。

```bash
python -m pip install -r requirements.txt
python scripts/fetch_sources.py   # 下载并按 SHA-256 校验上游源字体到 src/
python scripts/build_font.py      # 约 6 分钟；输出 12 个 TTF 和 build-info.json 到 dist/
python scripts/package_release.py # 生成 dist/CascadiaRound-<版本>.zip（只含 12 个 TTF）
python scripts/make_specimen.py   # 可选：重新生成 preview/specimen.png
```

- `build_font.py --variants SC` 或 `--only Regular,Bold` 可用于局部调试；`package_release.py` 会要求完整的 SC+TC 共 12 个字体。
- `fetch_sources.py --force` 可强制重新下载并校验源字体。
- `src/` 与 `dist/` 已加入 `.gitignore`（源字体约 126 MiB，不提交到仓库）。

`fetch_sources.py` 固定的上游源（均做 SHA-256 校验）：

| 来源 | 版本 | 取用的文件 |
| --- | --- | --- |
| [Cascadia Code](https://github.com/microsoft/cascadia-code/releases/tag/v2407.24) | 2407.24 | `CascadiaCode-2407.24.zip` 的 `ttf/static/` 下 6 个静态 TTF |
| [WenYuanFonts](https://github.com/takushun-wu/WenYuanFonts/tree/v1.110/ttf) | v1.110 | 文渊圆体 SC 的 Regular / SemiBold / Bold 静态 TTF |
| [Chiron GoRound TC](https://github.com/chiron-fonts/chiron-go-round-tc/tree/v1.012/STATIC_TTF) | v1.012 | 400R / 600SB / 700B 静态 TTF |

### 构建脚本在做什么

1. 删除 SC/TC 源字体中的布局表与 hinting 表，把 UPM 从 1000 放大到 2048；
2. 用 fontTools 的 `Merger` 把 Cascadia Code 与 WenYuan Rounded SC 或 Chiron GoRound TC 合并（拉丁/符号以 Cascadia 优先）；
3. 清理 cmap，只保留 Cascadia 原有码位和来自中文字体的东亚宽/全角码位；
4. 把来自中文字体的全角字形 advance 设为 2400 并平移居中，拉丁保持 1200；
5. 重建 name 表、OS/2 与 head 的 style 标志、字重和行高指标；
6. 断言宽度、覆盖、OpenType 特性、命名和 HarfBuzz shaping，写出 `dist/build-info.json`。

## GitHub Actions 与发布

工作流：[`.github/workflows/build.yml`](.github/workflows/build.yml)

- 推送到 `master`、创建 Pull Request 或手动触发：安装依赖、下载校验源字体、构建 12 个字体、打包，并上传 `CascadiaRound` artifact（仅包含 zip）。
- 推送形如 `v*` 的标签：在完成上述步骤后，使用 `GITHUB_TOKEN` 创建/更新 GitHub Release，**只上传 `CascadiaRound-<版本>.zip` 这一个资源**（GitHub 自动生成的 Source code 压缩包除外），不再上传单独的 TTF、build-info 或 LICENSE。
- 压缩包内的文件顺序与内容由 `package_release.py` 强制校验：必须恰好是 SC/TC 各 6 个 TTF，不允许其他文件。
- 发布说明在 [`.github/RELEASE_NOTES.md`](.github/RELEASE_NOTES.md)，发新版本前请先更新。

发布新版本：

```bash
git tag v1.002
git push origin v1.002
```

## 许可与署名

本项目字体是 OFL-1.1 下的修改版，合并自：

- Cascadia Code 2407.024，Copyright (c) 2019 - Present Microsoft Corporation，保留字体名 `Cascadia Code`，SIL Open Font License 1.1
- WenYuanFonts / 文渊圆体 WenYuan Rounded SC 1.110，Copyright (c) 2024-2026 Takushun Wu 及贡献者，保留字体名 `WenYuan Rounded`、`文渊圆体` 等，SIL Open Font License 1.1（见 [LICENSE](LICENSE) 与 [licenses/WenYuanFonts-LICENSE.md](licenses/WenYuanFonts-LICENSE.md)）
- Chiron GoRound TC / 昭源環方 1.012，Copyright 2024-2026 Tamcy；另有 Adobe 与 Nunito Sans Project Authors 的部分版权，SIL Open Font License 1.1（见 [licenses/ChironGoRoundTC-LICENSE.md](licenses/ChironGoRoundTC-LICENSE.md)）

输出字体改名为 `Cascadia Round SC` / `Cascadia Round TC`，未使用任何上游保留字体名；完整版权声明与 OFL 1.1 文本见 [LICENSE](LICENSE)，上游许可原文在 [licenses/](licenses)。本项目与 Microsoft、WenYuanFonts、Chiron Fonts 项目无关联。

## 目录结构

```
.
├── .github/
│   ├── RELEASE_NOTES.md
│   └── workflows/build.yml
├── licenses/
│   ├── CascadiaCode-LICENSE.txt
│   ├── ChironGoRoundTC-LICENSE.md
│   └── WenYuanFonts-LICENSE.md
├── preview/specimen.png
├── scripts/
│   ├── build_font.py
│   ├── fetch_sources.py
│   ├── make_specimen.py
│   └── package_release.py
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```
