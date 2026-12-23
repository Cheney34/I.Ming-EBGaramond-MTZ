# 一点明体 × EB Garamond · MTZ v2.1

把 **一点明体（I.Ming 8.10）的传承字形** 和 **EB Garamond 的西文 / 数字** 合并进一份
**wght 400–700 可变字体**，打成 MIUI / HyperOS 主题包 —— 「字体粗细」滑块可无级调节；
v2.1 把 8 个超出 hhea 度量的字形缩回框内，修掉 v2.0 的「字体下沉 / 通知变形」。

---

## 附件

| 文件 | 体积 | 说明 |
|---|---|---|
| `I.Ming-Garamond_v2.1.mtz` | 24.9 MiB（26,134,155 B） | 主题包本体，免 Root |
| `I.Ming-Garamond_v2.1.mtz.sha256` | — | `e1912aa292c572859fa3f1342bc361d872ce0023d5329b6adff18bd340369ef7` |

## 装法

1. 卸载旧版（v2.0 / v1.0），下载 `I.Ming-Garamond_v2.1.mtz`；
2. 设置 → 主题壁纸（主题商店）→ 我的 → 主题 → 从 SD 卡导入 / 本地导入；
3. 应用「一点明体 × EB Garamond」，**重启一次**；
4. 设置 → 显示 → 字体 → 字体粗细，拖滑块确认文字随档位变粗 / 变细。

> 提示「主题不兼容 / 签名校验失败」时，说明你的机型签名策略不同，需要自己重签再导入。

## v2.1 改了什么：修「字体下沉」/ 微信通知变形

**根因**：Android / Skia 的 `includeFontPadding` 取的是字体 bbox（`head.yMax` / `yMin`），不是 hhea。
一点明体里这几个字形远在 ascent 之外：

| 字形 | yMax | yMin | 处理 |
|---|---|---|---|
| `uni2E3A.vert`（竖向二全长划线） | 2624 | −1068 | 绕中心缩到 2045 / −489 |
| `U+3031` `U+3032`（竖向叠字符） | 2515 | −1055 | 绕中心缩到 2045 / −585 |
| 5 个 EB Garamond 重音复合字 | 2046~2098 | ≥ −31 | 保基线缩到 2045 |

`head.yMax` 被撑到 **2624 = 1.28 em**（ascent 只有 2045）→ 每个开了 `includeFontPadding` 的 TextView
顶部多出 0.28 em、底部多出 0.19 em 的空白：文字整体下沉，两行通知被撑出卡片而变形。
v2.1 在构建时用 `fit_vertical_bbox()` 把这 8 个字形缩回框内（其余 60,581 个字形一个点不动），
`head.yMin/yMax` = −650 / 2045 ≤ hhea 度量 (2045 / −671)。

## 包里是什么

- `description.xml`：`<MIUI-Theme>`，`version` 2.1 / `uiVersion` 10，`<fontWeight>400,450,500,550,600,650,700</fontWeight>`（与 `fvar` 命名实例一致），
  中文 + en_US 本地化块；
- `fonts/Roboto-Regular.ttf`：43,589,424 B，60,597 glyph / 60,017 cmap，可变字体 wght 400–700，`head` bbox = −650 / 2045；
- `preview/preview_fonts_0..4.jpg`（1080×1920，第 5 张为「字重阶梯」400–700）+ `preview_fonts_small_0.png`（285×74）。

中西文分工：CJK / 假名 / 全角标点 / 注音 / 希腊 / 西里尔 / IPA 共 59,650 码位取一点明体；
ASCII / Latin-1 / Latin Ext-A·B / 通用标点 / 货币 共 367 码位取 EB Garamond（upem 1000 → 2048，cap height 对齐）。

可变字重（v2.0 起）：西文 / 数字用 EB Garamond 自己的 400→700 插值（HarfBuzz 实测 `0` advance 400→1076、550→1130、700→1183）；
中文 700 端由 `synth.py` 沿轮廓法线外扩 21.3 单位合成（带碰撞限幅）；60,588 / 60,589 个字形带 `gvar` 变体。

垂直度量（未变）：hhea / OS·2 typo / OS·2 win 统一为 asc 2045 / desc −671，总行高 1.326 em（MiSans 同值），
字框中心对齐数字墨迹中心 —— 32px 字 / 39px 框居中偏差从 −1.4px 修到 −0.1px，电量数字不会下沉。

## 已知限制（先看这一段再决定要不要装）

| 限制 | 说明 |
|---|---|
| 中文粗体是合成的 | 一点明体只有 Regular；400→700 是逐点法线外扩插值，不是手绘 Bold，笔画密集的字在 650–700 会偏黑 |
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
