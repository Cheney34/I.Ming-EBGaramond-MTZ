# 一点明体 EB Garamond · I.Ming × EB Garamond

> MIUI / HyperOS 字体主题：**中文取一点明体（I.Ming 8.10，传承字形）**，**西文、数字与半角标点取 EB Garamond**，
> 合并成一份 **wght 400–700 可变字体** `Roboto-Regular.ttf`，打成免 Root 的 `.mtz` 主题包。

![预览](docs/preview_fonts_0.jpg)

---

## 当前版本

| 组件 | 版本 | 产物 |
|---|---|---|
| 项目 / Release | **2.2** | — |
| MTZ 主题（免 Root） | 2.2 | `I.Ming-Garamond_v2.2.mtz`（27.6 MiB，28,980,525 B） |
| 字体文件（包内） | I.Ming 8.10 + EB Garamond, **wght 400–700** | `fonts/Roboto-Regular.ttf`（43,592,716 B） |

改动记录见 [CHANGELOG.md](CHANGELOG.md)。下载见
[Releases](https://github.com/Cheney34/I.Ming-EBGaramond-MTZ/releases)。

### 成品规格

| 项目 | 数值 |
|---|---|
| 字形数 / 码位 | 60,597 glyph / 60,017 cmap |
| 字重 | **可变字体 `wght` 400–700**（默认 400）；`fvar` 7 个命名实例 400/450/…/700；`gvar` + `HVAR` + `STAT`；60,588 / 60,589 个字形有变体数据 |
| 中文粗体范围 | **v2.2**：700 master 外扩量 `VF_D` = **42.6**（v2.1 为 21.3，翻倍）；`一` 的笔画厚度 207 → 311 单位（+50.2%），密字在 650–700 由碰撞限幅自动收住 |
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
| 用的是 v1.0 静态版 | 换 v2.2 | v1.0 没有 `fvar`/`gvar`，小米的「字体粗细」滑块锁死；v2.0 起补上了 `wght 400–700` |
| 装过 v2.0，觉得文字偏下 | 换 v2.2 | v2.0 的 `head` bbox 被 3 个超界字形撑到 2624（1.28 em），Android 按 bbox 加顶部留白 → 文字下沉；v2.1 起把 8 个字形缩回框内 |
| 装过 v2.1，觉得最粗还不够粗 | 换 v2.2 | v2.1 的 700 外扩 21.3（Noto Serif SC Regular→Bold 量级），只像半粗；v2.2 把 `VF_D` 翻倍到 42.6，最粗一档明显重一个量级 |
| 想同时换 emoji | 不含 | 本包**只换字体，不动 emoji**；emoji 见作者另一个项目 [chiron-apple-emoji](https://github.com/Cheney34/chiron-apple-emoji) |
| 想要全角标点居中的版本 | 换 `I.MingCP-8.10.ttf` | 覆盖 `src/I.Ming-8.10.ttf`（并把 `scripts/common.py` 的 `IM_SHA256` 改掉）后重跑；见[构建与发版](docs/构建与发版.md) |

装完怎么验：设置 → 显示 → 字体，能看到「一点明体 × EB Garamond」并生效即为成功。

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
python scripts/02_build_vf.py         # ② wght 400–700 可变字体 → work/vf/Roboto-Regular-VF.ttf（2 核约 10–12 min）
python scripts/03_pack_mtz.py         # ③ 预览 + description.xml + dist/I.Ming-Garamond_v2.2.mtz
```

- `build_mtz.py`：`--no-kern`（不移植字距对）、`--static-mtz`（旧路线：再打一份静态 `-static.mtz`）、`--stage`。
- `02_build_vf.py`：`--masters`（只生成 master-700 调试）。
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
| 中文 / 假名 / 全角标点 / 希腊 / 西里尔 / IPA 等 | I.Ming 8.10 Regular 原样 | I.Ming Regular 沿轮廓法线**外扩 21.3 单位**（碰撞限幅 clamp，避免细笔画并死），由 `synth.py` 合成 |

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

### 7. v2.2：把最粗一档加粗（`VF_D` 21.3 → 42.6）

v2.0 / v2.1 的 700 端按 Noto Serif SC Regular→Bold 的位移量校准（10.4@1000 × 2.048 = 21.3）——
按滑杆拖到最右也只是“半粗”，跟别家字体的细/常规档比都显细。
v2.2 把 `common.py` 的 `VF_D` 翻倍到 **42.6**：CJK 700 master 沿法线外扩 42.6 单位（@2048），
`一` 的笔画厚度 207 → 311 单位（+50.2%）；西文 / 数字仍用 EB Garamond 自己的 wght 700 真粗体（不受影响）。
`synth.py` 的碰撞限幅（每点最多走相邻轮廓间距的 45%）保证密字/细笔画在 650–700 自己收住：`國`/`書`/`體` 在 42.6 时框格仍通、不糊成一团；
再加到 55 以上部分密字开始并笔（试过 70 会成黑块），所以 42.6 是这版取的上限。

---

## 已知限制

| 限制 | 说明 |
|---|---|
| 中文粗体是合成的 | 一点明体官方只有 Regular 一个字重；400→700 是逐点法线外扩插值，不是手绘 Bold。v2.2 的 700 外扩到 42.6，密字在 650–700 会偏黑（限幅内已尽量收住），预览第 5 页可看 |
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
