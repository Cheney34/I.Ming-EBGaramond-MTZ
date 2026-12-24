# 第三方资源与授权

本仓库**只分发代码**（构建脚本）与预览图。字体由使用者在本地从官方来源获取，再用脚本处理。

| 资源 | 权利方 | 授权 | 能否再分发 |
|---|---|---|---|
| I.Ming（一点明体）8.10 | I.Font Project（一点字坊） | [IPA Font License 1.0](https://github.com/ichitenfont/I.Ming/blob/master/8.10/IPA_Font_License_Agreement_v1.0.md) | ✅ 可（须附协议文本；衍生字体沿用 IPA 协议） |
| EB Garamond（`EBGaramond[wght].ttf`） | Georg Duffner / Octavio Pardo（Sorkin Type），Google Fonts 收录 | [SIL Open Font License 1.1](https://github.com/google/fonts/blob/main/ofl/ebgaramond/OFL.txt) | ✅ 可（保留版权声明；衍生字体不得使用 Reserved Font Name） |
| fontTools | 社区 | MIT | ✅ |
| Pillow | 社区 | MIT-CMU (HPND) | ✅ |
| numpy | 社区 | BSD-3-Clause | ✅ |
| uharfbuzz（可选） | 社区 | MIT | ✅ |

## 关于字体

和苹方 / SF Pro 不同，本项目两套源字体**都允许再分发**。本仓库仍按惯例不提交字体二进制
（`src/`、`work/`、`dist/` 均 `.gitignore`），由 `scripts/01_fetch_sources.py` 按固定 URL + SHA-256 下载：

- I.Ming：`ichitenfont/I.Ming` → `8.10` 目录 → `I.Ming-8.10.ttf`（`cba13b75…`）
- EB Garamond：`google/fonts` → `ofl/ebgaramond` → `EBGaramond[wght].ttf`（`ef9512f9…`）

## 衍生说明

构建脚本会替换拉丁字形、移植字距、改写垂直度量，并为 I.Ming 合成 700 端轮廓（`synth.py` 外扩），产物属于**衍生字体**。对外分发 MTZ 或合并字体时：

- 保留 I.Ming 的版权与 IPA 协议文本（`src/IPA_Font_License_Agreement_v1.0.md`）；
- 保留 EB Garamond 的 OFL 文本（`src/OFL.txt`），衍生字体不要使用其 Reserved Font Name。

## 关于 Release 附件

Release 附件里的 `I.Ming-Garamond_v2.3_Standard.mtz` 与 `I.Ming-Garamond_v2.3_Bold.mtz` 是作者用上述脚本构建的成品，
依 I.Ming（IPA 1.0）与 EB Garamond（OFL 1.1）原授权分发；附件的存在不改变上述授权状况。
