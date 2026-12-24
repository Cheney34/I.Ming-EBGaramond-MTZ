# 一点明体 EB Garamond · I.Ming × EB Garamond

> MIUI / HyperOS 字体主题：**中文取一点明体（I.Ming 8.10，传承字形）**，**西文、数字与半角标点取 EB Garamond**，
> 合并成一份 **wght 400–700 可变字体** `Roboto-Regular.ttf`，打成免 Root 的 `.mtz` 主题包。
> **v2.4 起同一版本分两个分支：标准版（沿用 v2.2，`VF_D=42.6`）与粗版（整条字重轴更重：400 档 = 标准版 700，700 档 `VF_D=70.0` / 限幅 0.65 / 西文 EBG 800），按需二选一安装。**

![预览](docs/preview_fonts_0.jpg)

![v2.4 标准版 vs 粗版](docs/preview_v24_compare.jpg)

---

## 当前版本

| 组件 | 版本 | 产物 |
|---|---|---|
| 项目 / Release | **2.4**（双分支） | — |
| MTZ 主题 · 标准版（免 Root） | 2.4 Standard | `I.Ming-Garamond_v2.4_Standard.mtz`（27.64 MiB，28,985,095 B） |
| MTZ 主题 · 粗版（免 Root） | 2.4 Bold | `I.Ming-Garamond_v2.4_Bold.mtz`（30.63 MiB，32,118,366 B） |
| 字体文件（包内） | I.Ming 8.10 + EB Garamond, **wght 400–700** | 标准版 `43,592,716 B` / 粗版 `46,310,056 B` |

改动记录见 [CHANGELOG.md](CHANGELOG.md)。下载见
[Releases](https://github.com/Cheney34/I.Ming-EBGaramond-MTZ/releases)。

### 成品规格

| 项目 | 数值 |
|---|---|
| 字形数 / 码位 | 60,597 glyph / 60,017 cmap |
| 字重 | **可变字体 `wght` 400–700**（默认 400）；`fvar` 7 个命名实例 400/450/…/700；`gvar` + `HVAR` + `STAT`；60,588 / 60,589 个字形有变体数据 |
| 中文粗体范围 | **v2.4 双分支**：标准版 `VF_D=42.6`、限幅 `0.45`（沿用 v2.2）；粗版整条轴更重：400 master = 标准版 700，700 master `VF_D=70.0`、限幅 `0.65`、西文 EB Garamond 800。48px 中文墨量（每字）：标准版 400/550/700 = 401.6 / 558.3 / 726.4；粗版 400/550/700 = 726.4 / 818.3 / 909.1（700 档 +25.2%） |
| 垂直度量 | hhea 2045 / -671 / 0；OS/2 typo 2045 / -671 / 0；win 2045 / 671（总行高 1.326 em，与 MiSans 同值） |
| 垂直 bbox | `head.yMax` 2045 / `yMin` −650 —— 8 个超界字形已缩回（见原理 6），全部落在 hhea 度量内 |
| 西文缩放 | cap height 对齐：I.Ming 的 H 顶 1464 ÷ EB Garamond 的 H 顶 653 = **2.24196**（700 实例另按 1464/654 缩放） |
| 替换码位 | 367 个（ASCII / Latin-1 / Latin Ext-A·B / 通用标点 / 货币符号里两边 cmap 都有的码位）；其中 365 个有轮廓，`0x2002` / `0x2003` 为空字形两侧皆空不改 |
| 保留码位 | 空格、NBSP、软连字符、`·`、`—`、`―`、`…` 仍用 I.Ming 原字形 |
| 字距 | EB Garamond 的 kern 对 1,971 对（ASCII + Latin-1），按 2.24196 放大后写入 I.Ming 的 kern 特性 |
| MTZ 内文件 | `description.xml`（`<fontWeight>` 400,450,…,700）+ `fonts/Roboto-Regular.ttf` + `preview/preview_fonts_0..4.jpg` + `preview_fonts_small_0.png` |

---

## 该装哪个

| 你的情况 | 装什么 | 说明 |
|---|---|---|
| 没 Root，只想换字体 | **MTZ** | 主题商店 / 主题壁纸 → 本地导入即可；装完重启一次，再到 设置 → 显示 → 字体 → 字体粗细 拖滑块 |
| 觉得 v2.2 的 700 档够用，或偏好文气、克制的粗体 | **v2.4 标准版** | 与 v2.2 完全同粗细（`VF_D=42.6`、限幅 `0.45`），只把版本号、主题名与预览升到 v2.4；已有 v2.2 可不换 |
| 手机上 100% 粗只像「中粗」，想要明显更粗的粗体 | **v2.4 粗版** | 整条轴上移：400 档就相当于标准版 700，700 档再推到 `D=70.0`、限幅 `0.65`、西文 EBG 800；同一 wght 下恒比标准版粗，700 档 48px 墨量约 **+25.2%** |
| 装过已撤回的 v2.3 | 换 v2.4 粗版 | v2.3 的 `D=52.0` 被 `0.45` 限幅钳制，实测与标准版 700 几乎无差，已撤销下架；v2.4 粗版重新制作 |
| 用的是 v1.0 静态版 / v2.0（文字偏下）/ v2.1（太细） | 换 v2.4（标准版或粗版） | v1.0 没有 `fvar`/`gvar` 滑块锁死；v2.1 起把 8 个超界字形缩回框内（修下沉 / 通知变形）；v2.2 起最粗档翻倍加粗 |
| 用第三方工具重打包 / 直接替换 TTF 导入 | 换用原版 MTZ | 绕过 `description.xml` 的 `<fontWeight>400,…,700</fontWeight>` 或只提取默认实例时，系统会把「100% 粗」当成对 400 的伪粗体，实际只到约 550 档，看到的不是 700 |
| 想同时换 emoji | 不含 | 本包**只换字体，不动 emoji**；emoji 见作者另一个项目 [chiron-apple-emoji](https://github.com/Cheney34/chiron-apple-emoji) |
| 想要全角标点居中的版本 | 换 `I.MingCP-8.10.ttf` | 覆盖 `src/I.Ming-8.10.ttf`（并把 `scripts/common.py` 的 `IM_SHA256` 改掉）后重跑；见[构建与发版](docs/构建与发版.md) |

装完怎么验：设置 → 显示 → 字体，能看到「一点明体 × EB Garamond · 标准版」或「· 粗版」并生效即为成功。

---

## 目录

| 目录 | 做什么 |
|---|---|
| [`scripts/`](scripts/) | 构建脚本（01 下载 → build_mtz 静态合并 → 02 可变字体 → 03 预览 / 打包） |
| [`docs/`](docs/) | 预览图、发版说明、构建与发版流程 |
| `src/` | ⚠️ 脚本下载的源字体与授权文本，**不入库** |
| `work/` `dist/` | 中间产物与成品，**不入库**（成品走 Release） |

---

## 快速开始

```bash
pip install -r requirements.txt

python scripts/01_fetch_sources.py    # 下载 I.Ming-8.10.ttf + EBGaramond[wght].ttf + 授权文本（约 26 MB）
python scripts/build_mtz.py           # ① 静态合并 → work/merge/Roboto-Regular.ttf（~30 s）

# 标准版（默认，D=42.6，与 v2.2 同粗细）
python scripts/02_build_vf.py --variant standard   # ② → work/vf/Roboto-Regular-VF.ttf（2 核约 10–12 min）
python scripts/03_pack_mtz.py --variant standard   # ③ → dist/I.Ming-Garamond_v2.4_Standard.mtz

# 粗版（400=标准版700，700 D=70 / 限幅0.65 / EBG800；一次遍历出两个 master）
python scripts/02_build_vf.py --variant bold       # ② → work/vf-bold/Roboto-Regular-VF.ttf（2 核约 12–14 min）
python scripts/03_pack_mtz.py --variant bold       # ③ → dist/I.Ming-Garamond_v2.4_Bold.mtz
```

- `build_mtz.py`：`--no-kern`（不移植字距对）、`--static-mtz`（旧路线：再打一份静态 `-static.mtz`）、`--stage`。
- `02_build_vf.py`：`--variant standard|bold`（默认 standard）、`--masters`（只生成 master 文件调试；bold 会生成 master-400/700 两个）。
- `03_pack_mtz.py`：`--variant standard|bold`（默认 standard）。
- 环境：Python 3.10+，fontTools + Pillow + numpy；可选 `pip install uharfbuzz` 做字距 / 变体验证。

完整流程与发版自查见 [docs/构建与发版.md](docs/构建与发版.md)。

---

## 原理速览

### 1. 为什么必须是可变字体（v2.0 改了什么）

MIUI / HyperOS 的「字体粗细」滑块靠字体里的 `wght` 轴（`fvar` / `gvar`）做无级插值；
v1.0 是静态单字重，没有轴，滑块就没得插（和你 `chiron-font` 6.7 把 VF 静态化后「滑块锁死」是同一个坑）。
v2.0 把合并字体升级为 **wght 400–700** 的可变字体，`description.xml` 的 `<fontWeight>` 列出与 `fvar` 命名实例一致的 7 档。

### 2. 两个 master 怎么来

| 位置 | master 400 | master 700 |
|---|---|---|
| 西文 + 数字（365 个有轮廓的码位） | EB Garamond VF @ wght=400 | **EB Garamond VF @ wght=700 的真实粗体**（advance 也跟着变宽，如数字 480→529@1000） |
| 中文 / 假名 / 全角标点 / 希腊 / 西里尔 / IPA 等 | 标准版：I.Ming Regular 原样；粗版：标准版 700 轮廓（D=42.6 / 限幅 0.45） | 标准版：法线外扩 **D=42.6**（限幅 0.45）；粗版：**D=70.0**（限幅 0.65）；由 `synth.py` 合成，西文粗版 700 档用 EBG 800 |

`varLib.build` 生成 `fvar` / `gvar` / `HVAR` / `STAT`。实测：VF 实例化到 400 / 700 后与两个 master 逐点坐标完全一致；
HarfBuzz 变体 shaping：`0` 的 advance 400→1076、550→1130、700→1183；`AV` 1237/1507 → 1296/1579。

### 3. 中西文分工

| 字符范围 | 来源 |
|---|---|
| CJK、假名、全角标点、注音、希腊 / 西里尔、IPA 等（59,650 码位） | I.Ming 8.10 |
| ASCII、Latin-1 补充、Latin Ext-A/B、通用标点、货币符号（367 码位） | EB Garamond（upem 1000 → 2048，cap height 对齐） |

### 4. 垂直度量：把「电量数字下沉」修掉

照 chiron-font `fix_metrics.py` 的做法，hhea / OS/2 typo / OS/2 win 三套度量一起改：行高总高固定 1.326 em（MiSans 的 1044 + 282），
字框中心 687 对齐 0–9 数字的墨迹中心。32px 字 / 39px 单行框的居中偏差 **-1.4px → -0.1px**。
只改 hhea 没用 —— `usWinAscent` 会把 `top` 锁死。

### 5. 字距

EB Garamond 的 GPOS kern（PairPos format 1/2，含类距）按 `(g1, g2)` 枚举求值，只取 ASCII + Latin-1，
值 × 2.24196 后用一个 class-based PairPos(format 2) 新 lookup 追加进 I.Ming 的 kern 特性。
HarfBuzz 实测 `AV`：1551 → 1237（-314）。

### 6. v2.1：把超界字形缩回 bbox —— 修「字体下沉」/ 通知变形

Android / Skia 的 `includeFontPadding` 取的是字体 bbox（`head.yMax` / `yMin`），不是 hhea。
I.Ming 里有 3 个字形远在 ascent 之外：`uni2E3A.vert`（竖向二全长划线，yMax 2624 / yMin −1068）、
`U+3031` `U+3032`（yMax 2515 / yMin −1055）；另有 5 个 EB Garamond 重音复合字到 2070~2098。
结果 `head.yMax` 被撑到 **2624 = 1.28 em**（ascent 只有 2045）：每个开了 `includeFontPadding` 的 TextView
顶部多出 0.28 em、底部多出 0.19 em 的空白 → 文字整体下沉，两行通知被撑出卡片而变形。

v2.1 在 `build_mtz.py` 的 `fit_vertical_bbox()` 把这 8 个字形等比缩回框内（保基线 / 绕中心，其余 60,581 个字形一个点不动），
`head.yMin/yMax` = −650 / 2045 ≤ hhea 度量。

### 7. v2.2 → v2.4：最粗档加粗、双分支与粗版重做

v2.0 / v2.1 的 700 端按 Noto Serif SC Regular→Bold 的位移量校准（10.4@1000 × 2.048 = 21.3），
拖到最右只是「半粗」。v2.2 把 `VF_D` 翻倍到 **42.6**（碰撞限幅 45%），`一` 的笔画厚度 207 → 311 单位（+50.2%），
西文 / 数字用 EB Garamond 自己的 wght 700 真粗体。

**为什么撤回 v2.3**：v2.3 粗版只把 700 档 `VF_D` 提到 52.0，但 `synth.py` 的碰撞限幅仍固定在 0.45（每个点最多走到相邻轮廓间距的 45%），
大量笔画点早已碰到限幅上限，多出来的 D 几乎不起作用：48px 中文墨量只增加约 4%，肉眼与标准版 700 无异，因此整版撤回。

**v2.4 粗版重新制作**：不再只推 700 一个点，而是把整条 `wght` 轴抬高：
- `master 400` = 标准版 700 的轮廓（`D=42.6` / 限幅 `0.45` / 西文 EBG 700）——粗版从标准版最粗档起步；
- `master 700` = `D=70.0` / 限幅 `0.65` / 西文 EBG 800；
- 于是同一 `wght` 下粗版全程比标准版粗：400 档已等于标准版 700，550 档超过标准版 700，700 档再重一档。

实测（48px 纯中文每字墨量）：标准版 400/550/700 = 401.6 / 558.3 / 726.4；粗版 400/550/700 = 726.4 / 818.3 / 909.1；
700 档 **+25.2%**。粗版 400 档即标准版 700（+80.9% vs 标准版 400），不会再出现「粗版和标准版最粗一模一样」。
碰撞限幅放宽到 0.65 后，`D=70` 的密字（國/體/書/齋/鬱/囊/龜）在 62px 已很重、接近并笔边缘但仍可辨；特密字排版建议用标准版或把系统字号保持在 100%。

`head` bbox 仍强制保持 −650 / 2045（粗版 400 档轮廓里 EBG700 的重音字形本来会顶到 2220；若不锁定，Android `includeFontPadding` 会把文字撑下沉），
垂直度量、字距、cmap、`gvar` 结构与标准版一致。
注意：绕过 MTZ 的 `description.xml` 或只提取默认静态实例导入时，系统读不到 7 档 `fontWeight`，「100% 粗」会退化成伪粗体（约 550 档观感）；请用原版 MTZ 并确认主题名为「· 标准版」或「· 粗版」。

---

## 已知限制

| 限制 | 说明 |
|---|---|
| 中文粗体是合成的 | 一点明体官方只有 Regular 一个字重；字重是逐点法线外扩插值，不是手绘 Bold。标准版 700 外扩 42.6 / 限幅 0.45，粗版 700 外扩 70.0 / 限幅 0.65，密字在 650–700 会偏黑；粗版的 齋/鬱/囊 等特密字接近并笔边缘，介意请用标准版 |
| 粗版整体偏重 | 粗版的 400 档就等于标准版 700，默认/轻量档也很粗；想要细一点的正文请用标准版 |
| 没有 <400 的细字重 | `wght` 下限 400：滑块左端即 Regular，想更细请换轻字重源字体（如思源宋体 Light） |
| 未移植 fi/fl 连字 | I.Ming 没有拉丁连字 lookup，EB Garamond 的 liga（fi / fl / ff）本包没有 |
| 未做真机长测 | 校验在 fontTools / Pillow / HarfBuzz 层完成（fvar/gvar/HVAR/STAT、实例化对拍、变体 shaping、cmap、度量、bbox、zip 结构）；v2.1 的 bbox 修复来自真机反馈但还没收到装后回执 |
| 西文覆盖范围 | 只替换两边 cmap 都有的 367 个西文码位；I.Ming 缺的 Latin Ext-B 等码位没有补 |
| MTZ 签名 | 不同机型 / 系统版本的签名校验策略不同，提示「主题不兼容」时需自己重签 |
| 酷安 / 微博不跟随 | 这类 App 自带字体或渲染器，任何系统级字体替换都无效 |

---

## 文档

- [构建与发版](docs/构建与发版.md) — 从源码到 MTZ，以及发版前自查清单
- [变更记录](CHANGELOG.md) — 每个版本改了什么、哪些已知问题还没做
- [发版说明](docs/release-notes.md) — 当前 Release 正文
- [第三方资源与授权](THIRD-PARTY.md) — I.Ming / EB Garamond 的授权状况
- [源码索引](SOURCE_INDEX.md) — 每个脚本对应哪一步、产出什么

---

## 许可

- 本仓库的**代码**（构建脚本）：MIT，见 [LICENSE](LICENSE)
- I.Ming：IPA Font License 1.0（I.Font Project / 一点字坊）；EB Garamond：SIL OFL 1.1（Sorkin Type / Google Fonts）。
  两者都允许再分发，但本仓库仍**不分发字体二进制**（`src/`、`work/`、`dist/` 全部 `.gitignore`），
  由 `scripts/01_fetch_sources.py` 从上游官方地址按 SHA-256 获取。见 [THIRD-PARTY.md](THIRD-PARTY.md)

## 致谢

- [ichitenfont/I.Ming · 8.10](https://github.com/ichitenfont/I.Ming/tree/master/8.10) — 中文骨架（一点字坊 I.Font Project）
- [EB Garamond · google/fonts](https://github.com/google/fonts/tree/main/ofl/ebgaramond) — 西文 / 数字（SIL OFL 1.1）
- [chiron-apple-emoji](https://github.com/Cheney34/chiron-apple-emoji) — MTZ 结构、西文替换、度量修正与字重合成的参考实现
- [PingFang-SFPro-MTZ](https://github.com/Cheney34/PingFang-SFPro-MTZ) — 仓库结构、法线外扩合成字重（`synth.py`）与发版流程参考
- fontTools、Pillow、numpy
