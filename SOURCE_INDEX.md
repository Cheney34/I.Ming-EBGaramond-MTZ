# 源码索引（2026-12-23）

对应出货版本 **v1.0**。

| 源码 | 对应产物 | 说明 |
|---|---|---|
| `scripts/01_fetch_sources.py` | `src/I.Ming-8.10.ttf`、`src/EBGaramond-VF.ttf`、`src/OFL.txt`、`src/IPA_Font_License_Agreement_v1.0.md` | 下载源字体与授权文本（URL + SHA-256 固定版本） |
| `scripts/build_mtz.py` | `work/merge/Roboto-Regular.ttf`、`work/mtz/**`、`dist/I.Ming-Garamond_v1.0.mtz` | 合并中西文 → 字距 → 度量 → 预览 → 打包 |
| `scripts/common.py` | — | 路径、版本号、源字体 URL / SHA-256、码位块、度量常量 |

## 关键常量（`scripts/common.py`）

```python
BLOCKS        = ASCII(0x21-0x7E) / Latin-1 补充 + Ext-A·B(0xC0-0x24F)
                / Ext Additional(0x1E00-0x1EFF) / 通用标点(0x2000-0x206F) / 货币(0x20A0-0x20BF)
KEEP          = 0x20 0xA0 0xAD 0xB7 0x2014 0x2015 0x2026    # 保留 I.Ming 原字形
KERN_BLOCKS   = ASCII + Latin-1（0xC0-0xFF）
LINE_TOTAL_EM = 1.326    # 总行高 = MiSans 的 1044 + 282
VERSION       = "1.0"    # MTZ 文件名与 description.xml 的 <version>
```

改版本号、标题、码位范围、度量目标，只需要动 `scripts/common.py`。