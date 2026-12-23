# 变更记录

版本号规则：项目 / MTZ / 包内字体共用 `1.0`；`description.xml` 的 `<version>` 与它一致。

---

## 1.0 — 2026-12-23 — 首个版本

一点明体 × EB Garamond 第一版：把「I.Ming 8.10 传承字形 + EB Garamond 西文」这条链路跑通，
出一份能装进手机的 MTZ，并把步骤固化成可复现的脚本。

### 新增

- **`scripts/01_fetch_sources.py`**：从上游官方地址下载两套源字体与授权文本，
  用 SHA-256 固定版本（I.Ming-8.10.ttf `cba13b75…`、EBGaramond[wght].ttf `ef9512f9…`）。
- **`scripts/build_mtz.py`**：一条命令走完 合并 → 字距 → 度量 → 预览 → 打包。
  - 拉丁替换：EB Garamond（`wght` 400 默认实例）的 367 个码位按 cap height 等比缩放 2.24196 写进 I.Ming（upem 2048），
    `0x20 / 0xA0 / 0xAD / 0xB7 / 0x2014 / 0x2015 / 0x2026` 保留 I.Ming 原字形；
  - 字距：EB Garamond kern 的 1,971 对（ASCII + Latin-1）按 scale 放大，写入 I.Ming `kern` 特性的新 PairPos(format 2) lookup；
  - 垂直度量：hhea / OS·2 typo / OS·2 win 统一 asc 2045 / desc -671，总行高 2716（1.326 em），
    字框中心 687 = 数字墨迹中心；32px 字 / 39px 框的居中偏差 -1.4px → -0.1px；
  - 预览：4 张 1080×1920 `preview_fonts_0..3.jpg` + 285×74 `preview_fonts_small_0.png`；
  - 打包：`description.xml`（`<MIUI-Theme>`，`fontWeight=400`，`uiVersion=10`）+ `fonts/Roboto-Regular.ttf` → `.mtz`。
- **`scripts/common.py`**：路径、版本、源字体 URL/SHA-256、码位块、度量常量。
- **`docs/`**：预览图、发版说明、构建与发版流程；`.github/workflows/ci.yml`：语法检查 + 冒烟构建 + 二进制入库守卫。

### 已知未做

| 项 | 原因 |
|---|---|
| 真机长测 | 校验只在 fontTools / Pillow / HarfBuzz 层完成 |
| 多字重 | 一点明体官方只有 Regular 一个字重 |
| fi / fl 连字 | I.Ming 没有拉丁连字 lookup，未从 EB Garamond 移植 liga |
| 西文扩展区 | 只替换两边 cmap 都有的码位，I.Ming 缺的 Latin Ext-B 等没有补 |
| Root 模块 / emoji | 只出 MTZ；emoji 由 chiron-apple-emoji 那条线负责 |