# Cascadia Round SC / TC / NF

[![Build fonts](https://github.com/kkkunny/Cascadia-Round/actions/workflows/build.yml/badge.svg)](https://github.com/kkkunny/Cascadia-Round/actions/workflows/build.yml)
[![Latest release](https://img.shields.io/github/v/release/kkkunny/Cascadia-Round)](https://github.com/kkkunny/Cascadia-Round/releases/latest)
[![License: OFL 1.1](https://img.shields.io/badge/license-OFL--1.1-blue.svg)](LICENSE)

Cascadia Code 的拉丁字母、符号与连字 + 圆体中文字形，中英文宽度严格 2:1 的等宽字体。

![Cascadia Round SC](preview/specimen.png)

![2:1 对齐](preview/2-1.png)

## 下载

从 [Releases](https://github.com/kkkunny/Cascadia-Round/releases/latest) 下载对应变体：

| 变体 | 压缩包 | 字体家族 |
| --- | --- | --- |
| SC（简体中文） | `CascadiaRoundSC-<版本>.zip` | `Cascadia Round SC` |
| SC NF（简体中文 + Nerd 图标） | `CascadiaRoundSCNF-<版本>.zip` | `Cascadia Round SC NF` |
| TC（繁體中文） | `CascadiaRoundTC-<版本>.zip` | `Cascadia Round TC` |
| TC NF（繁體中文 + Nerd 图标） | `CascadiaRoundTCNF-<版本>.zip` | `Cascadia Round TC NF` |

每个压缩包内只有该变体的 6 个 TTF 字体文件，不含其他内容。

## 安装

**Windows**：解压后选中所需的 6 个 TTF，右键「为所有用户安装」，然后重启编辑器。

**macOS / Linux**：

```bash
# 以 SC 为例；TC / NF 换成对应前缀
mkdir -p ~/Library/Fonts        # Linux 用 ~/.local/share/fonts
cp CascadiaRoundSC-*.ttf ~/Library/Fonts/
fc-cache -f                     # Linux 需要
```

**VS Code**：

```json
{
  "editor.fontFamily": "'Cascadia Round SC'",
  "editor.fontLigatures": true
}
```

繁體中文环境使用 `Cascadia Round TC`。Nerd Font 图标版本把字体家族换成 `Cascadia Round SC NF` / `Cascadia Round TC NF`，其余用法相同。

## 字体

| 变体 | 字体家族 | 拉丁与符号 | 中文与东亚字形 |
| --- | --- | --- | --- |
| SC | `Cascadia Round SC` | Cascadia Code 2407.024 | WenYuan Rounded SC 1.110（文渊圆体） |
| SC NF | `Cascadia Round SC NF` | Cascadia Code NF 2407.024 | WenYuan Rounded SC 1.110（文渊圆体） |
| TC | `Cascadia Round TC` | Cascadia Code 2407.024 | Chiron GoRound TC 1.012（昭源環方） |
| TC NF | `Cascadia Round TC NF` | Cascadia Code NF 2407.024 | Chiron GoRound TC 1.012（昭源環方） |

- 每个变体 6 个字重：Regular、Italic、SemiBold、SemiBold Italic、Bold、Bold Italic
- 拉丁字符 advance 1200/2048 em，东亚宽/全角 advance 2400/2048 em
- 每个变体包含 20,992 个 CJK 统一表意文字，保留 Cascadia Code 的 OpenType 特性与编程连字
- 中文使用上游可变字体实例化：SC wght 444/629/733，TC wght 442/625/730（Regular / SemiBold / Bold），按拉丁字重补偿视觉重量
- NF 变体额外包含 Cascadia Code NF 的 Nerd Font 图标

## 构建

```bash
python -m pip install -r requirements.txt
python scripts/fetch_sources.py
python scripts/build_font.py
python scripts/package_release.py
python scripts/make_specimen.py   # 可选：重新生成 preview/ 下的两张图
```

`dist/` 中生成 24 个 TTF（4 个变体 × 6 字重），并分别打包为 `CascadiaRoundSC-<版本>.zip`、`CascadiaRoundSCNF-<版本>.zip`、`CascadiaRoundTC-<版本>.zip`、`CascadiaRoundTCNF-<版本>.zip`。

## 许可

字体以 SIL Open Font License 1.1 发布，完整声明见 [LICENSE](LICENSE)，上游许可原文见 [licenses/](licenses)。
