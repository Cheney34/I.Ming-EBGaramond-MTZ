# 一点明体 × EB Garamond · MTZ v2.2

把 **一点明体（I.Ming 8.10）的传承字形** 和 **EB Garamond 的西文 / 数字** 合并进一份
**wght 400–700 可变字体**，打成 MIUI / HyperOS 主题包 —— 「字体粗细」滑块可无级调节。
v2.2 把最粗一档（wght 700）整体加粗：中文 700 master 的法线外扩量 **D 21.3 → 42.6（×2）**，滑杆拖到最右明显更重；
同时保留 v2.1 的 bbox 修复（文字下沉 / 通知变形）。

---

## 附件

| 文件 | 体积 | 说明 |
|---|---|---|
| `I.Ming-Garamond_v2.2.mtz` | 27.6 MiB（28,980,525 B） | 主题包本体，免 Root |
| `I.Ming-Garamond_v2.2.mtz.sha256` | — | `92f114c7dee95512e5a1f72fd12a3d6ec58d8b720bfe9924d0d9c206ed65cca5` |

## 装法

1. 卸载旧版（v2.1 / v2.0 / v1.0），下载 `I.Ming-Garamond_v2.2.mtz`；
2. 设置 → 主题壁纸（主题商店）→ 我的 → 主题 → 从 SD 卡导入 / 本地导入；
3. 应用「一点明体 × EB Garamond」，**重启一次**；
4. 设置 → 显示 → 字体 → 字体粗细，拖滑块确认文字随档位变粗 / 变细（最右 = 700）。

> 提示「主题不兼容 / 签名校验失败」时，说明你的机型签名策略不同，需要自己重签再导入。

## v2.2 改了什么：最粗一档加粗（D 21.3 → 42.6）

v2.1 的 700 端按 Noto Serif SC Regular→Bold 的位移量校准（10.4@1000 × 2.048 = 21.3），拖到最右只像「半粗」，
比别家字体的细 / 常规档还细。v2.2 把 CJK 的 700 master 外扩量翻倍：

| 等级 | `VF_D`（@2048） | `一` 笔画厚度（bbox 高） | 观感 |
|---|---|---|---|
| 400（Regular） | — | 207 | 一点明体原样 |
| v2.0 / v2.1 的 700 | 21.3 | 258（+24.6%） | 半粗，只比 Regular 重一点 |
| **v2.2 的 700** | **42.6** | **311（+50.2%）** | **粗体：竖笔/横笔整体厚一档，密字框格仍通** |
| （试过，未采用）55 / 70 | 55 / 70 | — | 55 密字开始并笔，70 成黑块 |

- `synth.py` 的碰撞限幅（每个点最多走相邻轮廓间距的 45%）不变：细笔画、密字到了上限自动收住，不会糊成一团；
- 西文 / 数字仍用 EB Garamond 自己的 wght 700 **真粗体**（轮廓、字宽都来自 EBG，不受 D 影响）；
- 400 端、字距（1,971 对）、垂直度量（asc 2045 / desc −671）、bbox 修复全部不变；
- 中间各档（450–650）按 400→700 线性插值，整条滑杆都比 v2.1 更粗。

## v2.1 的修复（沿用）

`head` bbox 里的 `uni2E3A.vert`（yMax 2624）、`U+3031` `U+3032`（2515）等 8 个超界字形已缩回框内，
`head.yMin/yMax` = −650 / 2045 ≤ hhea 度量 (2045 / −671)。Android 的 `includeFontPadding` 不再给每行文字多加顶部留白，文字下沉 / 通知变形不再出现。

## 包里是什么

- `description.xml`：`<MIUI-Theme>`，`version` 2.2 / `uiVersion` 10，`<fontWeight>400,450,500,550,600,650,700</fontWeight>`（与 `fvar` 命名实例一致），
  中文 + en_US 本地化块；
- `fonts/Roboto-Regular.ttf`：43,592,716 B，60,597 glyph / 60,017 cmap，可变字体 wght 400–700，`head` bbox = −650 / 2045；
- `preview/preview_fonts_0..4.jpg`（1080×1920，第 5 张为「字重阶梯」400–700）+ `preview_fonts_small_0.png`（285×74）。

中西文分工：CJK / 假名 / 全角标点 / 注音 / 希腊 / 西里尔 / IPA 共 59,650 码位取一点明体；
ASCII / Latin-1 / Latin Ext-A·B / 通用标点 / 货币 共 367 码位取 EB Garamond（upem 1000 → 2048，cap height 对齐）。

可变字重（v2.0 起）：西文 / 数字用 EB Garamond 自己的 400→700 插值（HarfBuzz 实测 `0` advance 400→1076、550→1130、700→1183）；
中文 700 端由 `synth.py` 沿轮廓法线外扩合成（带碰撞限幅）；60,588 / 60,589 个字形带 `gvar` 变体。

垂直度量（未变）：hhea / OS·2 typo / OS·2 win 统一为 asc 2045 / desc −671，总行高 1.326 em（MiSans 同值），
字框中心对齐数字墨迹中心 —— 32px 字 / 39px 框居中偏差从 −1.4px 修到 −0.1px，电量数字不会下沉。

## 已知限制（先看这一段再决定要不要装）

| 限制 | 说明 |
|---|---|
| 中文粗体是合成的 | 一点明体只有 Regular；400→700 是逐点法线外扩插值，不是手绘 Bold。v2.2 的 700 外扩到 42.6，密字在 650–700 会偏黑（限幅内已尽量收住） |
| 没有 <400 的细字重 | `wght` 下限 400：滑块左端即 Regular |
| 无 fi / fl 连字 | EB Garamond 的 `liga` 没有移植 |
| 未真机长测 | 校验都在 fontTools / Pillow / HarfBuzz 层：fvar/gvar/HVAR/STAT、实例化对拍、变体 shaping、cmap、度量偏差、bbox、zip 结构 |
| 西文覆盖 | 只换两边 cmap 都有的 367 个码位，Latin Ext-B 等没有补 |
| 酷安 / 微博不跟随 | 这类 App 自带字体或渲染器，任何系统级字体替换都无效 |

## 授权与分发

- 一点明体（I.Ming）：**IPA Font License 1.0**（I.Font Project / 一点字坊）
- EB Garamond：**SIL Open Font License 1.1**（Sorkin Type / Google Fonts）

两者均允许再分发。本 Release 附件由仓库脚本构建，依上述两份协议分发；详见
[THIRD-PARTY.md](https://github.com/Cheney34/I.Ming-EBGaramond-MTZ/blob/main/THIRD-PARTY.md)。