## Cascadia Round SC / TC 1.001

**Cascadia Code 的拉丁字母、符号与编程连字**，加上区域圆体中文字形：

- **SC（简体中文）**：文渊圆体 WenYuan Rounded SC 1.110
- **TC（繁體中文）**：昭源環方 Chiron GoRound TC 1.012

每个变体各带 6 个字重：Regular、Italic、SemiBold、SemiBold Italic、Bold、Bold Italic。

### 下载

本版本只提供一个带版本号的组合压缩包：

- `CascadiaRound-1.001.zip`：压缩包内只有 12 个 TTF 字体文件（SC / TC 各 6 个），不含其他文件

### 规格与验证

- 字体家族名：`Cascadia Round SC` / `Cascadia Round TC`
- UPM 2048；拉丁 advance 1200/2048 em；东亚宽/全角 advance 2400/2048 em → 严格 2:1
- SC：39,516 glyphs；20,992 个 CJK 统一表意文字；184 个假名
- TC：55,141 glyphs；20,992 个 CJK 统一表意文字；189 个假名；11,172 个谚文
- 两个变体的 GB2312、GBK、Big5 汉字覆盖率均为 100%
- 保留 Cascadia Code 的 OpenType 特性与编程连字，HarfBuzz shaping 与源字体一致
- 中文只收编东亚宽/全角字符；中文全角标点占 2 格，弯引号、破折号、省略号沿用 Cascadia 的 1 格形式
- 中文源为 unhinted 静态字体，拉丁保留 Cascadia 的 hinting

### 说明

- WenYuanFonts 只提供简体中文（SC）字形，因此 TC 采用 Maple Mono V8 同款搭配的昭源環方（Chiron GoRound TC）
- 不含 Nerd Font 图标
- 中文字体独有的非宽字符（如 ①、部分拉丁扩展）不会并入，缺字会回退到系统字体并可能破坏对齐
- 斜体字重的中文保持正体

字体遵循 SIL Open Font License 1.1；版权声明与上游许可见仓库的 `LICENSE` 和 `licenses/` 目录。详细说明见 [README](https://github.com/kkkunny/Cascadia-Round-CN#readme)。
