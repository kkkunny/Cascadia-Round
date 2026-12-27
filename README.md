# Cascadia Round SC / TC

[![Build fonts](https://github.com/kkkunny/Cascadia-Round-CN/actions/workflows/build.yml/badge.svg)](https://github.com/kkkunny/Cascadia-Round-CN/actions/workflows/build.yml)
[![Latest release](https://img.shields.io/github/v/release/kkkunny/Cascadia-Round-CN)](https://github.com/kkkunny/Cascadia-Round-CN/releases/latest)
[![License: OFL 1.1](https://img.shields.io/badge/license-OFL--1.1-blue.svg)](LICENSE)

Cascadia Code 的拉丁字母、符号与连字 + 圆体中文字形，中英文宽度严格 2:1 的等宽字体。

![Cascadia Round SC](preview/specimen.png)

![2:1 对齐](preview/2-1.png)

## 下载

从 [Releases](https://github.com/kkkunny/Cascadia-Round-CN/releases/latest) 下载对应变体：

| 变体 | 压缩包 | 字体家族 |
| --- | --- | --- |
| SC（简体中文） | `CascadiaRoundSC-<版本>.zip` | `Cascadia Round SC` |
| TC（繁體中文） | `CascadiaRoundTC-<版本>.zip` | `Cascadia Round TC` |

每个压缩包内只有该变体的 6 个 TTF 字体文件，不含其他内容。

## 安装

**Windows**：解压后选中所需的 6 个 TTF，右键「为所有用户安装」，然后重启编辑器。

**macOS / Linux**：

```bash
# SC（TC 换成 CascadiaRoundTC-*.ttf）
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

繁體中文环境使用 `Cascadia Round TC`。其他编辑器或终端直接选择对应家族名即可。

## 字体

| 变体 | 拉丁字符与连字 | 中文与东亚字形 | 字重 |
| --- | --- | --- | --- |
| SC | Cascadia Code 2407.024 | WenYuan Rounded SC 1.110（文渊圆体） | Regular、Italic、SemiBold、SemiBold Italic、Bold、Bold Italic |
| TC | Cascadia Code 2407.024 | Chiron GoRound TC 1.012（昭源環方） | 同上 |

- 拉丁字符 advance 1200/2048 em，东亚宽/全角 advance 2400/2048 em
- 两个变体各含 20,992 个 CJK 统一表意文字
- 保留 Cascadia Code 的 OpenType 特性与编程连字

## 构建

```bash
python -m pip install -r requirements.txt
python scripts/fetch_sources.py
python scripts/build_font.py
python scripts/package_release.py
python scripts/make_specimen.py   # 可选：重新生成 preview/ 下的两张图
```

构建结果在 `dist/`：SC、TC 各 6 个 TTF，以及分别打包的 `CascadiaRoundSC-<版本>.zip` 和 `CascadiaRoundTC-<版本>.zip`。

## 许可

字体以 SIL Open Font License 1.1 发布，完整声明见 [LICENSE](LICENSE)，上游许可原文见 [licenses/](licenses)。
