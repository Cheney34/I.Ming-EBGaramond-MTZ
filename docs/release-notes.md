# 一点明体 × EB Garamond · MTZ v2.0

把 **一点明体（I.Ming 8.10）的传承字形** 和 **EB Garamond 的西文 / 数字** 合并进一份
**wght 400–700 可变字体**，打成 MIUI / HyperOS 主题包 —— 「字体粗细」滑块可无级调节。

---

## 附件

| 文件 | 体积 | 说明 |
|---|---|---|
| `I.Ming-Garamond_v2.0.mtz` | 24.9 MiB（26,134,015 B） | 主题包本体，免 Root |
| `I.Ming-Garamond_v2.0.mtz.sha256` | — | `3d4f00986b5d1b36f207a299ce7b702460c6a7bb6a083130d1121a005cfdfe43` |

## 装法

1. 卸载旧版（v1.0 静态版），下载 `I.Ming-Garamond_v2.0.mtz`；
2. 设置 → 主题壁纸（主题商店）→ 我的 → 主题 → 从 SD 卡导入 / 本地导入；
3. 应用「一点明体 × EB Garamond」，**重启一次**；
4. 设置 → 显示 → 字体 → 字体粗细，拖滑块确认文字随档位变粗 / 变细。

> 提示「主题不兼容 / 签名校验失败」时，说明你的机型签名策略不同，需要自己重签再导入。

## v2.0 改了什么：粗细滑块能动了

v1.0 是静态单字重，没有 `fvar` / `gvar`，小米的「字体粗细」滑块（靠 `wght` 轴做无级插值）拖不动。
v2.0 把字体升级为 **wght 400–700** 可变字体（默认 400，`fvar` 7 个命名实例 400/450/…/700，带 `gvar` / `HVAR` / `STAT`）：

- **西文 + 数字**：EB Garamond 自己的 400→700 插值（master 700 用 EB Garamond VF 实例化到 wght=700 的**真实粗体**）。
  HarfBuzz 实测：`0` 的 advance 400→1076、550→1130、700→1183；`AV` 字距 1237/1507 → 1296/1579。
- **中文**：一点明体只有 Regular 一个字重，700 端由 `synth.py` 沿轮廓法线外扩 21.3 单位合成（带碰撞限幅），
  中间字重由 `gvar` 插值；60,588 / 60,589 个字形带变体数据。
- 实例化到 400 / 700 后与两个 master 逐点坐标差为 0。

## 包里是什么

- `description.xml`：`<MIUI-Theme>`，`version` 2.0 / `uiVersion` 10，`<fontWeight>400,450,500,550,600,650,700</fontWeight>`（与 `fvar` 命名实例一致），
  中文 + en_US 本地化块；
- `fonts/Roboto-Regular.ttf`：43,589,372 B，60,597 glyph / 60,017 cmap，可变字体 wght 400–700；
- `preview/preview_fonts_0..4.jpg`（1080×1920，第 5 张为「字重阶梯」400–700）+ `preview_fonts_small_0.png`（285×74）。

中西文分工：CJK / 假名 / 全角标点 / 注音 / 希腊 / 西里尔 / IPA 共 59,650 码位取一点明体；
ASCII / Latin-1 / Latin Ext-A·B / 通用标点 / 货币 共 367 码位取 EB Garamond（upem 1000 → 2048，cap height 对齐）。

垂直度量（未变）：hhea / OS·2 typo / OS·2 win 统一为 asc 2045 / desc −671，总行高 1.326 em（MiSans 同值），
字框中心对齐数字墨迹中心 —— 32px 字 / 39px 框居中偏差从 −1.4px 修到 −0.1px，电量数字不会下沉。

## 已知限制（先看这一段再决定要不要装）

| 限制 | 说明 |
|---|---|
| 中文粗体是合成的 | 一点明体只有 Regular；400→700 是逐点法线外扩插值，不是手绘 Bold，笔画密集的字在 650–700 会偏黑 |
| 没有 <400 的细字重 | `wght` 下限 400：滑块左端即 Regular |
| 无 fi / fl 连字 | EB Garamond 的 `liga` 没有移植 |
| 未真机长测 | 校验都在 fontTools / Pillow / HarfBuzz 层：fvar/gvar/HVAR/STAT、实例化对拍、变体 shaping、cmap、度量偏差、zip 结构 |
| 西文覆盖 | 只换两边 cmap 都有的 367 个码位，Latin Ext-B 等没有补 |
| 酷安 / 微博不跟随 | 这类 App 自带字体或渲染器，任何系统级字体替换都无效 |

## 授权与分发

- 一点明体（I.Ming）：**IPA Font License 1.0**（I.Font Project / 一点字坊）
- EB Garamond：**SIL Open Font License 1.1**（Sorkin Type / Google Fonts）

两者均允许再分发。本 Release 附件由仓库脚本构建，依上述两份协议分发；详见
[THIRD-PARTY.md](https://github.com/Cheney34/I.Ming-EBGaramond-MTZ/blob/main/THIRD-PARTY.md)。