# 一点明体 EB Garamond · I.Ming × EB Garamond

> MIUI / HyperOS 字体主题：**中文取一点明体（I.Ming 8.10，传承字形）**，**西文、数字与半角标点取 EB Garamond**，
> 合并成一份静态单字重 `Roboto-Regular.ttf`，打成免 Root 的 `.mtz` 主题包。

![预览](docs/preview_fonts_0.jpg)

---

## 当前版本

| 组件 | 版本 | 产物 |
|---|---|---|
| 项目 / Release | **1.0** | — |
| MTZ 主题（免 Root） | 1.0 | `I.Ming-Garamond_v1.0.mtz`（15.6 MiB） |
| 字体文件（包内） | I.Ming 8.10 + EB Garamond 400 | `fonts/Roboto-Regular.ttf`（25,942,712 B） |

改动记录见 [CHANGELOG.md](CHANGELOG.md)。下载见
[Releases](https://github.com/Cheney34/I.Ming-EBGaramond-MTZ/releases)。

### 成品规格

| 项目 | 数值 |
|---|---|
| 字形数 / 码位 | 60,597 glyph / 60,017 cmap |
| 字重 | 静态单字重 Regular（无 `fvar`，粗体由 Android 合成） |
| 垂直度量 | hhea 2045 / -671 / 0；OS/2 typo 2045 / -671 / 0；win 2045 / 671（总行高 1.326 em，与 MiSans 同值） |
| 西文缩放 | cap height 对齐：I.Ming 的 H 顶 1464 ÷ EB Garamond 的 H 顶 653 = **2.24196** |
| 替换码位 | 367 个（ASCII / Latin-1 / Latin Ext-A·B / 通用标点 / 货币符号里两边 cmap 都有的码位） |
| 保留码位 | 空格、NBSP、软连字符、`·`、`—`、`―`、`…` 仍用 I.Ming 原字形 |
| 字距 | EB Garamond 的 kern 对 1,971 对（ASCII + Latin-1），按 2.24196 放大后写入 I.Ming 的 kern 特性 |
| MTZ 内文件 | `description.xml` + `fonts/Roboto-Regular.ttf` + `preview/preview_fonts_0..3.jpg` + `preview_fonts_small_0.png` |

---

## 该装哪个

| 你的情况 | 装什么 | 说明 |
|---|---|---|
| 没 Root，只想换字体 | **MTZ** | 主题商店 / 主题壁纸 → 本地导入即可 |
| 想同时换 emoji | 不含 | 本包**只换字体，不动 emoji**；emoji 见作者另一个项目 [chiron-apple-emoji](https://github.com/Cheney34/chiron-apple-emoji) |
| 想要全角标点居中的版本 | 换 `I.MingCP-8.10.ttf` | 覆盖 `src/I.Ming-8.10.ttf`（并把 `scripts/common.py` 的 `IM_SHA256` 改掉）后重跑；见[构建与发版](docs/构建与发版.md) |

装完怎么验：设置 → 显示 → 字体，能看到「一点明体 × EB Garamond」并生效即为成功。

---

## 目录

| 目录 | 做什么 |
|---|---|
| [`scripts/`](scripts/) | 构建脚本（01 下载源字体 → build_mtz 合并 / 预览 / 打包） |
| [`docs/`](docs/) | 预览图、发版说明、构建与发版流程 |
| `src/` | ⚠️ 脚本下载的源字体与授权文本，**不入库** |
| `work/` `dist/` | 中间产物与成品，**不入库**（成品走 Release） |

---

## 快速开始

```bash
pip install -r requirements.txt

python scripts/01_fetch_sources.py    # 下载 I.Ming-8.10.ttf + EBGaramond[wght].ttf + 授权文本（约 26 MB）
python scripts/build_mtz.py           # 合并 → 预览 → 打包 dist/I.Ming-Garamond_v1.0.mtz（~20 s）
```

`build_mtz.py` 的选项：`--no-kern`（不移植字距对）、`--version`、`--out`、`--stage`。
环境：Python 3.10+，fontTools + Pillow；可选 `pip install uharfbuzz` 做字距验证。

完整流程与发版自查见 [docs/构建与发版.md](docs/构建与发版.md)。

---

## 原理速览

### 1. 为什么只有一个字体文件、单字重

MIUI / HyperOS 字体主题只认 `fonts/Roboto-Regular.ttf` 一个文件；一点明体官方只有 Regular 一个字重（没有 Bold），
所以这里不造变量字体：`description.xml` 的 `<fontWeight>` 写 400，粗体交给 Android 的合成粗体。

### 2. 中西文分工

| 字符范围 | 来源 |
|---|---|
| CJK、假名、全角标点、注音、希腊 / 西里尔、IPA 等（59,650 码位） | I.Ming 8.10 |
| ASCII、Latin-1 补充、Latin Ext-A/B、通用标点、货币符号（367 码位） | EB Garamond（`wght` 400 默认实例，upem 1000 → 2048） |

### 3. 垂直度量：把「电量数字下沉」修掉

照 chiron-font `fix_metrics.py` 的做法，hhea / OS/2 typo / OS/2 win 三套度量一起改：行高总高固定 1.326 em（MiSans 的 1044 + 282），
字框中心 687 对齐 0–9 数字的墨迹中心。32px 字 / 39px 单行框的居中偏差 **-1.4px → -0.1px**。
只改 hhea 没用 —— `usWinAscent` 会把 `top` 锁死。

### 4. 字距

EB Garamond 的 GPOS kern（PairPos format 1/2，含类距）按 `(g1, g2)` 枚举求值，只取 ASCII + Latin-1，
值 × 2.24196 后用一个 class-based PairPos(format 2) 新 lookup 追加进 I.Ming 的 kern 特性。
HarfBuzz 实测 `AV`：1551 → 1237（-314）。

---

## 已知限制

| 限制 | 说明 |
|---|---|
| 单字重 | 一点明体只有 Regular；标题的粗体是 Android 合成假粗 |
| 未移植 fi/fl 连字 | I.Ming 没有拉丁连字 lookup，EB Garamond 的 liga（fi / fl / ff）本包没有 |
| 未做真机长测 | 校验在 fontTools / Pillow / HarfBuzz 层完成（cmap、glyph 数、度量偏差、kern 生效、zip 结构），还没装到手机上长测 |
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
- [chiron-apple-emoji](https://github.com/Cheney34/chiron-apple-emoji) — MTZ 结构、西文替换与度量修正的参考实现
- [PingFang-SFPro-MTZ](https://github.com/Cheney34/PingFang-SFPro-MTZ) — 仓库结构与发版流程参考
- fontTools、Pillow