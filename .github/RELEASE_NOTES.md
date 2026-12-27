## Cascadia Round SC / TC / NF 1.003

Cascadia Code 的拉丁字母、符号与编程连字，搭配圆体中文字形，中英文宽度严格 2:1。

### 变更

- SC / TC 中文改用上游可变字体实例化，补偿此前相对 Maple Mono CN 偏细的问题
- 实例化字重：SC wght 444/629/733，TC wght 442/625/730，分别对应 Regular / SemiBold / Bold（斜体沿用同字重中文）

### 下载

- `CascadiaRoundSC-1.003.zip`：`Cascadia Round SC`（简体中文），6 个 TTF
- `CascadiaRoundSCNF-1.003.zip`：`Cascadia Round SC NF`（简体中文 + Nerd Font 图标），6 个 TTF
- `CascadiaRoundTC-1.003.zip`：`Cascadia Round TC`（繁體中文），6 个 TTF
- `CascadiaRoundTCNF-1.003.zip`：`Cascadia Round TC NF`（繁體中文 + Nerd Font 图标），6 个 TTF

每个压缩包内只有对应变体的 6 个 TTF，不含其他文件。

### 规格

- 每个变体 6 个字重：Regular、Italic、SemiBold、SemiBold Italic、Bold、Bold Italic
- 拉丁与符号：Cascadia Code 2407.024；NF 变体使用 Cascadia Code NF 2407.024（含 Nerd Font 图标）
- 中文：WenYuan Rounded SC 1.110 可变字体（SC / SC NF）；Chiron GoRound TC 1.012 可变字体（TC / TC NF）
- UPM 2048；拉丁 advance 1200/2048 em；东亚宽/全角 advance 2400/2048 em（严格 2:1）
- 每个变体包含 20,992 个 CJK 统一表意文字，并保留 Cascadia Code 的 OpenType 特性与编程连字

字体遵循 SIL Open Font License 1.1；版权声明与上游许可见仓库的 `LICENSE` 与 `licenses/`。
