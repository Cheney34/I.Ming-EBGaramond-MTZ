# 源码索引（2026-12-24）

对应出货版本 **v2.2**。

| 源码 | 对应产物 | 说明 |
|---|---|---|
| `scripts/01_fetch_sources.py` | `src/I.Ming-8.10.ttf`、`src/EBGaramond-VF.ttf`、`src/OFL.txt`、`src/IPA_Font_License_Agreement_v1.0.md` | 下载源字体与授权文本（URL + SHA-256 固定版本） |
| `scripts/build_mtz.py` | `work/merge/Roboto-Regular.ttf`（加 `--static-mtz` 时才出 `dist/*-static.mtz`） | 第 1 步：合并中西文 → 字距 → 度量 → bbox 缩回（`fit_vertical_bbox`）→ 静态合并字体 |
| `scripts/synth.py` | — | 字重合成：沿轮廓法线外扩 + 碰撞限幅（`glyph_geometry` / `offset_points`） |
| `scripts/02_build_vf.py` | `work/vf/master-400.ttf`、`master-700.ttf`、`work/vf/Roboto-Regular-VF.ttf` | 第 2 步：两个 master → `varLib.build` → `fvar` / `gvar` / `HVAR` / `STAT`；后处理 name / OS2 / STAT |
| `scripts/03_pack_mtz.py` | `work/mtz-vf/**`、`dist/I.Ming-Garamond_v2.2.mtz` | 第 3 步：预览（0–3 + 字重阶梯 4）→ `description.xml`（fontWeight 7 档）→ 打包 |
| `scripts/common.py` | — | 路径、版本号、源字体 URL / SHA-256、码位块、度量常量、可变字重常量 |

## 关键常量（`scripts/common.py`）

```python
BLOCKS        = ASCII(0x21-0x7E) / Latin-1 补充 + Ext-A·B(0xC0-0x24F)
                / Ext Additional(0x1E00-0x1EFF) / 通用标点(0x2000-0x206F) / 货币(0x20A0-0x20BF)
KEEP          = 0x20 0xA0 0xAD 0xB7 0x2014 0x2015 0x2026    # 保留 I.Ming 原字形
KERN_BLOCKS   = ASCII + Latin-1（0xC0-0xFF）
LINE_TOTAL_EM = 1.326    # 总行高 = MiSans 的 1044 + 282
VERSION       = "2.2"    # MTZ 文件名与 description.xml 的 <version>

WEIGHTS       = [400, 450, 500, 550, 600, 650, 700]   # fvar 命名实例 = description.xml <fontWeight>
VF_MIN/VF_DEF/VF_MAX = 400 / 400 / 700               # fvar wght 轴
VF_D          = 42.6     # 700 master 的 CJK 法线外扩量（font units @2048；v2.2 由 21.3 翻倍加粗）
```

改版本号、标题、码位范围、度量目标、字重范围，只需要动 `scripts/common.py`。
