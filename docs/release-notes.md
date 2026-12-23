# 一点明体 × EB Garamond · MTZ v1.0

把 **一点明体（I.Ming 8.10）的传承字形** 和 **EB Garamond 的西文 / 数字** 合并进一个静态单字重字体，
打成 MIUI / HyperOS 主题包。

---

## 附件

| 文件 | 体积 | 说明 |
|---|---|---|
| `I.Ming-Garamond_v1.0.mtz` | 15.6 MiB（16,385,329 B） | 主题包本体，免 Root |
| `I.Ming-Garamond_v1.0.mtz.sha256` | — | `4405f9ed669d58eaffbf5e08908351dfda8b36632586fce018622a6599a38e57` |

## 装法

1. 下载 `I.Ming-Garamond_v1.0.mtz`；
2. 设置 → 主题壁纸（主题商店）→ 我的 → 主题 → 从 SD 卡导入 / 本地导入；
3. 应用「一点明体 × EB Garamond」，重启一次更稳妥；
4. 设置 → 显示 → 字体，显示「一点明体 × EB Garamond」即成功。

> 提示「主题不兼容 / 签名校验失败」时，说明你的机型签名策略不同，需要自己重签再导入。

## 包里是什么

- `description.xml`：`<MIUI-Theme>`，`version` 1.0 / `uiVersion` 10，`<fontWeight>` 400，
  中文 + en_US 本地化块；
- `fonts/Roboto-Regular.ttf`：60,597 glyph / 60,017 cmap，静态单字重 Regular；
- `preview/preview_fonts_0..3.jpg`（1080×1920）+ `preview_fonts_small_0.png`（285×74）。

中西文分工：CJK / 假名 / 全角标点 / 注音 / 希腊 / 西里尔 / IPA 共 59,650 码位取一点明体；
ASCII / Latin-1 / Latin Ext-A·B / 通用标点 / 货币 共 367 码位取 EB Garamond（`wght` 400，upem 1000 → 2048，cap height 对齐）。

垂直度量：hhea / OS·2 typo / OS·2 win 统一为 asc 2045 / desc −671，总行高 1.326 em（MiSans 同值），
字框中心对齐数字墨迹中心 —— 32px 字 / 39px 框居中偏差从 −1.4px 修到 −0.1px，电量数字不会下沉。

字距：EB Garamond 的 kern 对 1,971 对（ASCII + Latin-1）已移植，`AV` 1551 → 1237。

## 已知限制（先看这一段再决定要不要装）

| 限制 | 说明 |
|---|---|
| 单字重 | 一点明体只有 Regular，粗体由 Android 合成假粗 |
| 无 fi / fl 连字 | EB Garamond 的 `liga` 没有移植 |
| 未真机长测 | 校验都在 fontTools / Pillow / HarfBuzz 层：表格完整性、cmap、度量偏差、kern 生效、zip 结构 |
| 西文覆盖 | 只换两边 cmap 都有的 367 个码位，Latin Ext-B 等没有补 |
| 酷安 / 微博不跟随 | 这类 App 自带字体或渲染器，任何系统级字体替换都无效 |

## 授权与分发

- 一点明体（I.Ming）：**IPA Font License 1.0**（I.Font Project / 一点字坊）
- EB Garamond：**SIL Open Font License 1.1**（Sorkin Type / Google Fonts）

两者均允许再分发。本 Release 附件由仓库脚本构建，依上述两份协议分发；详见
[THIRD-PARTY.md](https://github.com/Cheney34/I.Ming-EBGaramond-MTZ/blob/main/THIRD-PARTY.md)。