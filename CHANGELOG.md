# 变更记录

版本号规则：项目 / MTZ / 包内字体共用 `X.Y`；`description.xml` 的 `<version>` 与它一致。

---

## 2.4 — 2026-12-24 — 双分支（标准版 D=42.6 / 粗版重做：整条轴更重）

> v2.3（粗版 700 档 D=52.0）因为与标准版 700 几乎无差，已**撤回并下架**；v2.4 重新制作粗版。

社区与真机反馈：v2.2 的 700 档在手机 90% 字号、100% 粗下仍不够粗；同时排查到第三方重打包丢了
`description.xml` 的 `<fontWeight>` 7 档 / 只用默认 400 实例时，「100% 粗」会变成伪粗体（约 550 档观感）。
v2.3 试过只把 700 master 外扩从 42.6 提到 52.0，但碰撞限幅 0.45 早把笔画钳住：48px 中文覆盖率仅 37.0% → 38.6%（+4.2%），
用户反馈粗版和标准版最粗一模一样，遂整版撤回。v2.4 重做粗版：

### 变更

- `scripts/common.py`：`VERSION` 2.2 → 2.4；双分支 `VARIANTS = {standard, bold}`：
  - 标准版 `standard`：`VF_D_STANDARD=42.6`、`VF_CLEARANCE_STANDARD=0.45`、`VF_LATIN_STANDARD=700`（沿用 v2.2）；产物 `I.Ming-Garamond_v2.4_Standard.mtz`；
  - 粗版 `bold`：整条 `wght` 轴更重 —— `master 400 = 标准版 700`，`master 700` 用 `VF_D_BOLD=70.0`、`VF_CLEARANCE_BOLD=0.65`、`VF_LATIN_BOLD=800`；产物 `I.Ming-Garamond_v2.4_Bold.mtz`；
  - `title` 分别加「· 标准版」/「· 粗版」，两包可在主题列表里区分。
- `scripts/02_build_vf.py`：`--variant standard|bold`；标准版沿用单 master-700 流程；粗版一次几何遍历同时产出两个 master（同一套原始边界距离，分别按 0.45 / 0.65 限幅），`--masters` 只生成 master 文件；
  粗版锁定 `head` bbox 为 −650 / 2045，避免 Android `includeFontPadding` 被粗版默认轮廓的 EBG700 重音字形（yMax 2220）撑下沉。
- `scripts/03_pack_mtz.py`：`--variant standard|bold`；预览第 5 页、description.xml（version 2.4 / 对应标题 / 描述 / 7 档 fontWeight）随分支生成。
- CI 改为 matrix 两分支并行冒烟构建与断言（`dist/I.Ming-Garamond_v2.4_Standard.mtz`、`..._Bold.mtz`）。
- 文档同步：README、CHANGELOG、release-notes、构建与发版、SOURCE_INDEX、THIRD-PARTY；新增 `docs/preview_v24_compare.jpg` 同字重对比图。

### 实测

- 48px 纯中文每字墨量：标准版 400/550/700 = 401.6 / 558.3 / 726.4；粗版 400/550/700 = 726.4 / 818.3 / 909.1；700 档 **+25.2%**；
  粗版 400 档相对标准版 400：**+80.9%**；同一 wght 下粗版全程更粗。
- `一` 笔画厚度（bbox 高 @2048）：标准版 400 = 207、700 = 311；粗版 400 = 标准版 700 = 311、粗版 700 = 377。
- VF：标准版 `43,592,716 B`；粗版 `46,310,056 B`；
  两版均 60,597 glyph / 60,017 cmap / gvar 60,588 / fvar 7 实例 / HVAR + STAT，`head` bbox −650 / 2045、hhea 2045 / −671。
- MTZ 标准版：27.64 MiB（28,985,095 B），`sha256 = 03e1bd200f11727576cecdc3883cd81bc6bf29fd2eae2aac0a900576bda16337`。
- MTZ 粗版：30.63 MiB（32,118,366 B），`sha256 = c66cc004052c7c0d4703471d170a9446deb94e1a6c3ff8d396b37b73bfd13596`。

---

## 2.2 — 2026-12-24 — 最粗档加粗：`VF_D` 21.3 → 42.6

真机反馈：v2.1 的「最粗」还是不够粗 —— 拖到最右只像别家字体的细档。
v2.1 的 700 master CJK 外扩量 D = 21.3 是按 Noto Serif SC Regular→Bold 的位移量校准的，视觉上只到半粗。

### 变更

- `scripts/common.py`：`VF_D` 21.3 → **42.6**（2×）；`VERSION` 2.1 → 2.2。
- 重跑 `02_build_vf.py`（master-700 / VF）与 `03_pack_mtz.py`（预览 / description.xml / MTZ）：700 端 CJK 沿法线外扩 42.6 单位（碰撞限幅不变），
  西文 / 数字仍用 EB Garamond 自己的 wght 700 真粗体；400 端、字距、垂直度量、bbox 均不变。
- `03_pack_mtz.py` 预览脚注改 v2.2；CI 冒烟断言升到 `dist/I.Ming-Garamond_v2.2.mtz`。

### 实测

- `一` 笔画厚度（bbox 高）：400 → 207；v2.1 700 → 258（+24.6%）；v2.2 700 → 311（+50.2%）。
- 外观对照（62px 样张）：D = 32 仍偏半粗；**42.6 = 粗体档**（國/體/書 框格仍通）；55 密字开始并笔；70 成黑块 → 取 42.6。
- VF：43,592,716 B；`head` bbox 仍 ≤ hhea 度量；`fvar` 7 实例、`gvar` 60,588 字形不变；400 / 700 实例与 master 对拍一致。
- MTZ v2.2：27.6 MiB（28,980,525 B），`sha256 = 92f114c7dee95512e5a1f72fd12a3d6ec58d8b720bfe9924d0d9c206ed65cca5`。

---

## 2.1 — 2026-12-23 — 修「字体下沉」：把超界字形缩回 head bbox

真机反馈：v2.0 装上后文字整体偏下、微信通知被撑变形。
根因：Android/Skia 的 includeFontPadding 用字体 bbox（`head.yMax` / `yMin`）而不是 hhea；
I.Ming 的 `uni2E3A.vert`（yMax 2624 / yMin −1068）、`U+3031` `U+3032`（yMax 2515 / yMin −1055）把 bbox 撑到
2624（1.28 em），再加上 5 个 EB Garamond 重音复合字（2070~2098）超 ascent 2045 ——
每个 TextView 顶部多 0.28 em、底部多 0.19 em，文字下沉、两行通知撑出卡片。

### 修复

- `scripts/build_mtz.py` 新增 `fit_vertical_bbox()`：把 8 个超界字形缩回 `[−desc, asc]`（保基线 / 绕中心，按情况），其余 60,581 个字形不动；
  合并后 `head.yMin/yMax` = −650 / 2045 ≤ hhea (2045 / −671)。
- `common.py` VERSION 2.0 → 2.1；`03_pack_mtz.py` 预览脚注改 v2.1；CI 增加 `hhea == (2045, −671)` 与 `head.yMax ≤ ascent、head.yMin ≥ descent` 断言。
- 重跑：`work/merge` → `work/vf`（60,588 gvar / HVAR / STAT / fvar 不变）→ `I.Ming-Garamond_v2.1.mtz`。

### 实测

- VF：43,589,424 B；`head.yMax/yMin` = 2045 / −650；`gvar` 变体 60,588 个字形；400/700 实例与 master 对拍一致。
- MTZ v2.1：24.9 MiB（26,134,155 B），`sha256 = e1912aa292c572859fa3f1342bc361d872ce0023d5329b6adff18bd340369ef7`。

---

## 2.0 — 2026-12-23 — 可变字重（修「字体粗细」滑块）

v1.0 是静态单字重，没有 `fvar` / `gvar`；小米的「字体粗细」滑块靠 `wght` 轴做无级插值，轴没了就拖不动
（与 chiron-font 6.7 把 VF 静态化后「滑块锁死」是同一个坑）。
v2.0 把合并字体升级为 **wght 400–700** 的可变字体，并把 EB Garamond 自己的 400→700 插值带进来 ——
数字与西文在任意字重都是 EB Garamond 的字形，并随滑块变粗。

### 新增

- **`scripts/synth.py`**：字重合成（沿轮廓法线外扩 + 碰撞限幅），取自 `PingFang-SFPro-MTZ` 的 `lib/synth.py`。
- **`scripts/02_build_vf.py`**：两个 master → `varLib.build` 出 `fvar` / `gvar` / `HVAR` / `STAT`。
  - master 400 = `work/merge/Roboto-Regular.ttf` 原样；
  - master 700：365 个西文 / 数字码位 → EB Garamond VF 实例化到 `wght=700` 的**真实粗体**（不是把 400 轮廓拉定）；
    其余字形（CJK、假名、全角标点、希腊、西里尔、IPA…）→ I.Ming Regular 法线外扩 **D = 21.3**（@2048，碰撞限幅）；
  - 轴 `wght` 400–700（默认 400），7 个命名实例：400 Regular / 450 Book / 500 Medium / 550 DemiBold / 600 SemiBold / 650 Bold / 700 Black。
- **`scripts/03_pack_mtz.py`**：v2.0 打包 —— `description.xml` 的 `<fontWeight>400,450,500,550,600,650,700</fontWeight>` 与 `fvar` 命名实例一一对应；
  预览加第 5 页「字重阶梯」（400–700 逐档，Pillow `set_variation_by_axes` 渲染）。

### 变更

- `scripts/common.py`：`VERSION` 1.0 → **2.0**；新增 `WEIGHTS`、`VF_MIN/VF_DEF/VF_MAX`、`VF_D`、`MERGE_PATH`、`VF_PATH`。
- `scripts/build_mtz.py`：默认只产出 `work/merge/Roboto-Regular.ttf`（第 1 步）；旧静态 MTZ 路线改由 `--static-mtz` 显式触发，产物名加 `-static`。
- `requirements.txt`：新增 `numpy`。
- CI：冒烟构建改为 `01_fetch_sources → build_mtz → 02_build_vf → 03_pack_mtz` 全链路，并校验 `fvar` 轴与 `<fontWeight>`。

### 实测

- VF：43.5 MB（41.6 MiB）；`60,588 / 60,589` 个字形带 `gvar` 变体；实例化到 400 / 700 后与两个 master 逐点坐标差为 **0**。
- HarfBuzz 变体 shaping：`0` 的 advance 400→1076、550→1130、700→1183；`AV` 1237/1507 → 1296/1579。
- MTZ v2.0：24.9 MiB（26,134,015 B），`sha256 = 3d4f00986b5d1b36f207a299ce7b702460c6a7bb6a083130d1121a005cfdfe43`。

### 已知取舍

| 项 | 说明 |
|---|---|
| 中文 700 为合成粗体 | 一点明体只有 Regular；逐点外扩 21.3 单位，笔画密集的字在 650–700 偏黑，不是手绘 Bold |
| 轴下限 400 | 不能比 Regular 更细；要轻字重只能换源字体 |
| fi / fl 连字、西文扩展区 | 同 1.0，未做 |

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
