# Cascadia Round CN

[![Build fonts](https://github.com/kkkunny/Cascadia-Round-CN/actions/workflows/build.yml/badge.svg)](https://github.com/kkkunny/Cascadia-Round-CN/actions/workflows/build.yml)
[![Latest release](https://img.shields.io/github/v/release/kkkunny/Cascadia-Round-CN)](https://github.com/kkkunny/Cascadia-Round-CN/releases/latest)
[![License: OFL 1.1](https://img.shields.io/badge/license-OFL--1.1-blue.svg)](LICENSE)

**Cascadia Code × Maple Mono CN** 合成字体：保留 Cascadia Code 的拉丁字母、符号和编程连字，中文使用 Maple Mono CN（中文来自资源圆体 Resource Han Rounded），中英文宽度严格保持 **2:1**。

![specimen](preview/specimen.png)

## 下载与安装

前往 [Releases](https://github.com/kkkunny/Cascadia-Round-CN/releases/latest) 下载：

- `CascadiaRoundCN-<版本>.zip`：完整字体包（6 个 TTF、README、LICENSE、预览图和构建脚本，解压后字体位于根目录）
- `CascadiaRoundCN-*.ttf`：单独下载某个字重
- `build-info.json`：机器可读的字体度量与验证结果

每次发布都由 GitHub Actions 从标签对应的提交重新构建并校验。

### Windows

解压后选中 6 个 `.ttf` 文件，右键 → **为所有用户安装**（或双击安装），然后重启编辑器。

### macOS / Linux

在字体所在目录执行（本地构建时在 `dist/` 下）：

```bash
# macOS
mkdir -p ~/Library/Fonts
cp CascadiaRoundCN-*.ttf ~/Library/Fonts/

# Linux
mkdir -p ~/.local/share/fonts
cp CascadiaRoundCN-*.ttf ~/.local/share/fonts/
fc-cache -f
```

### VS Code

```json
{
  "editor.fontFamily": "'Cascadia Round CN'",
  "editor.fontLigatures": true
}
```

### Windows Terminal

```json
{
  "profiles": {
    "defaults": {
      "font": { "face": "Cascadia Round CN" }
    }
  }
}
```

### WezTerm

```lua
config.font = wezterm.font_with_fallback { 'Cascadia Round CN' }
```

## 为什么需要它

| 项目 | 单位宽度 | 相对于 2048 UPM |
| --- | --- | --- |
| Cascadia Code 拉丁字符 | 1200 / 2048 em | 0.5859375 em |
| 普通中文字体汉字 | 1 em | 1.0 em（与 Cascadia 搭配只有约 1.71:1） |
| **Cascadia Round CN 汉字** | **2400 / 2048 em** | **1.171875 em = 2 × 0.5859375 em** |

原版 Cascadia Code 的拉丁宽度是 0.586em，和任何标准 1em 的中文字体一起用都只有约 1.71:1，表格、ASCII 图和代码注释里的中文列会错位。本项目把每个汉字（以及全角/宽字符）的 advance 设为 2400、字形居中，让「两个英文格 = 一个汉字格」严格成立；拉丁部分的字形与 1200 格宽完全保持 Cascadia Code 原样。

## 包含的字重

| 文件 | 拉丁部分 | 中文部分 | 字重 |
| --- | --- | --- | --- |
| `CascadiaRoundCN-Regular.ttf` | Cascadia Code Regular | Maple Mono CN Regular | 400 |
| `CascadiaRoundCN-Italic.ttf` | Cascadia Code Italic | Maple Mono CN Regular（中文正体） | 400 Italic |
| `CascadiaRoundCN-SemiBold.ttf` | Cascadia Code SemiBold | Maple Mono CN SemiBold | 600 |
| `CascadiaRoundCN-SemiBoldItalic.ttf` | Cascadia Code SemiBold Italic | Maple Mono CN SemiBold（中文正体） | 600 Italic |
| `CascadiaRoundCN-Bold.ttf` | Cascadia Code Bold | Maple Mono CN Bold | 700 |
| `CascadiaRoundCN-BoldItalic.ttf` | Cascadia Code Bold Italic | Maple Mono CN Bold（中文正体） | 700 Italic |

每个文件约 18.4–18.6 MiB（包含 Maple CN 的完整 2 万多字形）。斜体字重的英文是 Cascadia 的真斜体，中文保持正体。

## 字符覆盖与验证结果

- 拉丁字母、数字、符号、编程连字：来自 Cascadia Code 2407.024；GSUB/GPOS 特性按源字重保留（`calt`、`rlig`、`ss02`、`ss19`、`ss20`、`zero`，斜体另有 `ss01`/`ss03`/`salt` 等）。用 HarfBuzz 对 `a -> b`、`x != y`、`a === b` 做 shaping，六个字重都与原版 Cascadia Code 结果一致。
- 中文、日文假名、全角标点：来自 Maple Mono CN 7.900（20,976 个 CJK 统一表意文字；189 个假名）。汉字覆盖：GB2312 6,763/6,763、GBK 20,902/20,902、Big5 13,061/13,061（均 100%）；不含谚文。
- 总 cmap：正体 23,939 个码位；斜体 23,568 个码位（Cascadia 斜体源本身少一些拉丁字形）。
- 中文全角标点（`，。、！？：；（）「」【】` 等）使用 Maple CN 的字形并占 2 格；`“” — …` 这类 Maple CN 自身按半角处理的字符沿用 Cascadia 的半角字形，占 1 格——与 Maple CN 的设计保持一致。
- 行高指标取 Cascadia Code Regular（`hhea`/`sTypo` 1900/-480/0，`usWin` 2226/614），六个字重统一。
- 每次构建都会重新执行宽度、覆盖、特性、命名与 shaping 断言，结果写入 `dist/build-info.json`（每个字体都有 `ok: true`）。

### 已知取舍

- 中文使用 Maple Mono CN 的 **unhinted** 源（UPM 从 1000 放大到 2048 后清除 hinting 指令）；拉丁部分仍保留 Cascadia 的 TrueType hinting。在低分辨率 Windows 屏幕上，中文小字的边缘可能略逊于带 hinting 的 Maple CN；如果很在意小字清晰度，可以改用 hinted 的 Maple CN 源，但 UPM 缩放后原有 hinting 指令不一定仍匹配。
- 没有内置 Nerd Fonts 图标。需要终端图标时可以把基座换成 Cascadia Code NF 重新构建，或继续用单独的 Nerd Font。
- 缺少的字形会回退到系统字体；这些字符无法继续保证 2:1。中文生僻字、韩文等可能触发回退。
- SemiBold 采用 OpenType typographic family 命名（家族名 `Cascadia Round CN`，Style `SemiBold`；传统应用里显示为 `Cascadia Round CN SemiBold`）。大多数编辑器直接选 `Cascadia Round CN` 即可，编辑器会自动使用 Regular/Bold/Italic。
- 字体已改名为 `Cascadia Round CN`，未使用 Cascadia Code 的 OFL 保留字体名。

## 从源码构建

需要 Python 3.10+（CI 使用 3.13）和网络访问 GitHub Release。测试环境：Python 3.13、fontTools 4.69.1、uharfbuzz 0.57.0（仅验证用）、Pillow 12.3.0（仅生成预览图）。

```bash
python -m pip install -r requirements.txt
python scripts/fetch_sources.py   # 下载并按 SHA-256 校验上游源字体到 src/
python scripts/build_font.py      # 约 2.5 分钟；输出到 dist/
python scripts/package_release.py # 生成 dist/CascadiaRoundCN-<版本>.zip 和 dist/LICENSE.txt
python scripts/make_specimen.py   # 可选：重新生成 preview/specimen.png
```

`build_font.py --only Regular,Bold` 可以只重建部分字重。`fetch_sources.py --force` 可强制重新下载源字体。

源字体固定在 `scripts/fetch_sources.py` 中：

- [Cascadia Code 2407.24](https://github.com/microsoft/cascadia-code/releases/tag/v2407.24)：`CascadiaCode-2407.24.zip` 中 `ttf/static/` 下的六个静态 TTF
- [Maple Mono v7.9](https://github.com/subframe7536/maple-font/releases/tag/v7.9)：`MapleMono-CN-unhinted.zip` 中的 Regular / SemiBold / Bold TTF

`src/` 与 `dist/` 已加入 `.gitignore`，不会提交到仓库。

### 构建脚本在做什么

1. 删除 Maple CN 源字体中的布局表与 hinting 表，把 UPM 从 1000 缩放到 2048；
2. 用 fontTools 的 `Merger` 把 Cascadia Code 与 Maple CN 合并（拉丁/符号以 Cascadia 优先，CJK 来自 Maple CN）；
3. 按 Unicode East Asian Width 把非拉丁字形宽度归一到 1 格（1200）或 2 格（2400），并平移字形使其居中；
4. 重建 name 表、OS/2 与 head 的 style 标志、字重和行高指标；
5. 断言宽度、覆盖、OpenType 特性、命名和 HarfBuzz shaping，写出 `dist/build-info.json`。

## GitHub Actions 与发布

工作流：[`.github/workflows/build.yml`](.github/workflows/build.yml)

- 推送到 `master`、提交 Pull Request 或手动触发：安装依赖并构建、打包，上传 `CascadiaRoundCN` artifact（zip 与 `build-info.json`）。
- 推送形如 `v*` 的标签：在完成上述步骤后，使用 `GITHUB_TOKEN` 创建 GitHub Release，上传六个 TTF、zip、`build-info.json` 与 `LICENSE.txt`。
- 发布说明在 [`.github/RELEASE_NOTES.md`](.github/RELEASE_NOTES.md)，发新版本前请先更新。

发布新版本：

```bash
git tag v1.001
git push origin v1.001
```

## 许可与署名

本项目字体是 OFL-1.1 下的修改版，合并自：

- Cascadia Code 2407.024，Copyright (c) 2019 - Present Microsoft Corporation，保留字体名 `Cascadia Code`，SIL Open Font License 1.1
- Maple Mono CN 7.900，Copyright 2022 The Maple Mono Project Authors，SIL Open Font License 1.1
- Maple Mono CN 的中文字形源自 Resource Han Rounded（Copyright © 2018—2022 Cyano Hao，SIL OFL 1.1；部分版权归 Adobe，保留字体名 `Source`），而 Resource Han Rounded 基于 Source Han Sans / Noto Sans CJK

输出字体改名为 `Cascadia Round CN`，遵循 OFL 的保留字体名条款；完整版权声明与 OFL 1.1 文本见 [`LICENSE`](LICENSE)。本项目与 Microsoft、Maple Mono 项目无关联。

## 目录结构

```
.
├── .github/
│   ├── RELEASE_NOTES.md
│   └── workflows/build.yml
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
