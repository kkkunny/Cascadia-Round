## Cascadia Round CN 1.000

Cascadia Code 2407.024 的拉丁字母、符号与编程连字，加上 Maple Mono CN 7.900（中文来自资源圆体 Resource Han Rounded）的中日文字形，合并为一套中英文严格 **2:1** 的等宽字体。

### 下载

- `CascadiaRoundCN-1.000.zip`：完整字体包（6 个 TTF、README、LICENSE、预览图和构建脚本）
- `CascadiaRoundCN-*.ttf`：单独字重：Regular、Italic、SemiBold、SemiBold Italic、Bold、Bold Italic
- `build-info.json`：机器可读的字体度量与验证结果

### 规格

- 字体家族名：`Cascadia Round CN`
- UPM 2048；拉丁 advance 1200/2048 em，东亚宽/全角 advance 2400/2048 em → 严格 2:1
- 20,976 个 CJK 统一表意文字 + 189 个日文假名；GB2312、GBK、Big5 汉字覆盖率 100%
- 保留 Cascadia Code 的 OpenType 特性与编程连字，HarfBuzz shaping 与源字体一致
- 中文全角标点占 2 格；弯引号、破折号、省略号沿用 Cascadia 的 1 格形式
- 中文来自 Maple Mono CN 的 unhinted 字形（UPM 1000→2048），拉丁保留 Cascadia 的 hinting

### 已知限制

- 不含 Nerd Font 图标与韩文字形
- 缺少的字形会回退到系统字体，可能会破坏 2:1 对齐
- 斜体字重的中文保持正体

字体遵循 SIL Open Font License 1.1；完整声明见仓库根目录 `LICENSE`。详细说明见 [README](https://github.com/kkkunny/Cascadia-Round-CN#readme)。
