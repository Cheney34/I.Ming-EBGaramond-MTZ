# 源码索引（2026-12-24）

对应出货版本 **v2.4（标准版 Standard / 粗版 Bold）**。

| 源码 | 对应产物 | 说明 |
|---|---|---|
| `scripts/01_fetch_sources.py` | `src/I.Ming-8.10.ttf`、`src/EBGaramond-VF.ttf`、`src/OFL.txt`、`src/IPA_Font_License_Agreement_v1.0.md` | 下载源字体与授权文本（URL + SHA-256 固定版本） |
| `scripts/build_mtz.py` | `work/merge/Roboto-Regular.ttf`（加 `--static-mtz` 时才出 `dist/*-static.mtz`） | 第 1 步：合并中西文 → 字距 → 度量 → bbox 缩回（`fit_vertical_bbox`）→ 静态合并字体 |
| `scripts/synth.py` | — | 字重合成：沿轮廓法线外扩 + 碰撞限幅（`glyph_geometry` / `offset_points`） |
| `scripts/02_build_vf.py` | `--variant standard` → `work/vf/**`；`--variant bold` → `work/vf-bold/**`（各含 master-400 / master-700 / Roboto-Regular-VF） | 第 2 步：standard 生成 master-700（D=42.6, 限幅 0.45, EBG700）；bold 一次遍历生成 master-400（=标准版 700）与 master-700（D=70.0, 限幅 0.65, EBG800）→ `varLib.build` → 后处理 name / OS2 / STAT，bold 锁定 head bbox 2045/-650 |
| `scripts/03_pack_mtz.py` | `--variant standard` → `work/mtz-standard/**`、`dist/I.Ming-Garamond_v2.4_Standard.mtz`；`--variant bold` → `work/mtz-bold/**`、`dist/I.Ming-Garamond_v2.4_Bold.mtz` | 第 3 步：预览（0–3 + 对应分支字重阶梯 4）→ `description.xml`（fontWeight 7 档 / 标题带标准版或粗版）→ 打包 |
| `scripts/common.py` | — | 路径、版本号、源字体 URL / SHA-256、码位块、度量常量、可变字重常量、双分支 `VARIANTS` |

## 关键常量（`scripts/common.py`）

```python
BLOCKS        = ASCII(0x21-0x7E) / Latin-1 补充 + Ext-A·B(0xC0-0x24F)
                / Ext Additional(0x1E00-0x1EFF) / 通用标点(0x2000-0x206F) / 货币(0x20A0-0x20BF)
KEEP          = 0x20 0xA0 0xAD 0xB7 0x2014 0x2015 0x2026    # 保留 I.Ming 原字形
KERN_BLOCKS   = ASCII + Latin-1（0xC0-0xFF）
LINE_TOTAL_EM = 1.326    # 总行高 = MiSans 的 1044 + 282
VERSION       = "2.4"    # MTZ 文件名与 description.xml 的 <version>

WEIGHTS       = [400, 450, 500, 550, 600, 650, 700]   # fvar 命名实例 = description.xml <fontWeight>
VF_MIN/VF_DEF/VF_MAX = 400 / 400 / 700               # fvar wght 轴
VF_D_STANDARD = 42.6     # 标准版：700 master 的 CJK 法线外扩量（font units @2048，沿用 v2.2）
VF_CLEARANCE_STANDARD = 0.45
VF_D_BOLD     = 70.0     # 粗版：700 master 的 CJK 法线外扩量（v2.4 重做）
VF_CLEARANCE_BOLD = 0.65
VF_LATIN_BOLD = 800      # 粗版 700 master 的 EB Garamond 字重（标准版为 700）
VARIANTS      = {standard: (D=42.6, c=0.45, EBG700) → ..._v2.4_Standard.mtz,
                 bold:     (400=标准版700, 700: D=70.0, c=0.65, EBG800) → ..._v2.4_Bold.mtz}
```

改版本号、标题、码位范围、度量目标、字重范围，只需要动 `scripts/common.py`。
