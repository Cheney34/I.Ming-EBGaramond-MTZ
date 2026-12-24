#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""I.Ming 8.10 × EB Garamond · MIUI / HyperOS MTZ — 共用常量与路径。"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, "src")
WORK_DIR = os.path.join(ROOT, "work")
DIST_DIR = os.path.join(ROOT, "dist")

IM_PATH = os.path.join(SRC_DIR, "I.Ming-8.10.ttf")
EB_PATH = os.path.join(SRC_DIR, "EBGaramond-VF.ttf")

VERSION = "2.3"
TITLE = "一点明体 × EB Garamond"
AUTHOR = "I.Ming × EB Garamond"

# ── 源字体：固定 URL + sha256（上游移动分支 / 换版本时脚本直接报错） ──
IM_URL = "https://raw.githubusercontent.com/ichitenfont/I.Ming/master/8.10/I.Ming-8.10.ttf"
IM_SHA256 = "cba13b75b050d671b611d0063147262e421e14359ad4530948b070f56111f0f3"
EB_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/ebgaramond/EBGaramond%5Bwght%5D.ttf"
EB_SHA256 = "ef9512f92f6d579e5dc75af59a5a4b1b8b47d2eda89e00b954d44520e5369027"
OFL_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/ebgaramond/OFL.txt"
OFL_SHA256 = "0985066662eb755ed3683ae5482a81a9195b49ce3f7e165cc2388b3dbece7dd7"
IPA_URL = "https://raw.githubusercontent.com/ichitenfont/I.Ming/master/8.10/IPA_Font_License_Agreement_v1.0.md"

# ── 构建参数（build_mtz.py 读） ─────────────────────────────────────────────
# 从 EB Garamond 取字形的码位块（与 chiron-font/build_v5.py 的 targets() 同一策略）
BLOCKS = [
    (0x21, 0x7E),      # ASCII（空格除外）
    (0xC0, 0x24F),     # Latin-1 补充 + Latin Extended-A/B
    (0x1E00, 0x1EFF),  # Latin Extended Additional
    (0x2000, 0x206F),  # 通用标点
    (0x20A0, 0x20BF),  # 货币符号
]
# 保留 I.Ming 原字形的码位：CJK 语境的空格/NBSP/软连字符/间隔号/破折号/省略号
KEEP = {0x20, 0x00A0, 0x00AD, 0x00B7, 0x2014, 0x2015, 0x2026}
# 只给这几个块移植 EB Garamond 的字距对（全量 50235 对太大，核心区已覆盖日常西文）
KERN_BLOCKS = [(0x21, 0x7E), (0xC0, 0xFF)]

# 垂直度量目标：总行高 1.326 em（MiSans 的 1044 + 282 = 1.326），
# 字框中心对齐数字墨迹中心，避免状态栏电量数字下沉。
LINE_TOTAL_EM = 1.326

# ── 可变字重（02_build_vf.py / 03_pack_mtz.py 读） ─────────────────────────
# description.xml 的 <fontWeight> 档位 = fvar 命名实例（每 50 一档）
WEIGHTS = [400, 450, 500, 550, 600, 650, 700]
VF_MIN, VF_DEF, VF_MAX = 400, 400, 700

# v2.3 起同一版本走两个分支：标准版沿用 v2.2（D=42.6），粗版把 700 master 推到 D=52。
# 700 master 的 CJK 外扩量（font units @2048）：
#   v1.0–v2.1 = 21.3（Noto Serif SC Regular→Bold 量级）
#   v2.2 / v2.3 标准版 = 42.6（翻倍，粗体明显重一档）
#   v2.3 粗版 = 52.0（+22%，手机 90% 字号下从「中粗」跨到更醒目的粗体观感）
# synth.py 的碰撞限幅（每点最多走相邻轮廓间距的 45%）保证密字/细笔画在 650–700 自己收住；
# 55 以上部分密字开始并笔（试过 70 会成黑块），所以 52 是粗版取的稳妥上限。
VF_D_STANDARD = 42.6
VF_D_BOLD = 52.0

VARIANTS = {
    "standard": {
        "label": "标准版",
        "vf_d": VF_D_STANDARD,
        "vf_subdir": "vf",
        "out_name": "I.Ming-Garamond_v%s_Standard.mtz" % VERSION,
        "title": TITLE + " · 标准版",
        "desc_zh": "一点明体 8.10（传承字形）· 西文 EB Garamond · 可变字重 wght 400–700 · 标准版（沿用 v2.2 粗细 D=42.6）",
        "desc_en": "I.Ming 8.10 (inherited glyphs) · EB Garamond Latin · variable wght 400-700 · Standard (same as v2.2, D=42.6)",
    },
    "bold": {
        "label": "粗版",
        "vf_d": VF_D_BOLD,
        "vf_subdir": "vf-bold",
        "out_name": "I.Ming-Garamond_v%s_Bold.mtz" % VERSION,
        "title": TITLE + " · 粗版",
        "desc_zh": "一点明体 8.10（传承字形）· 西文 EB Garamond · 可变字重 wght 400–700 · 粗版（700 档更粗，D=52）",
        "desc_en": "I.Ming 8.10 (inherited glyphs) · EB Garamond Latin · variable wght 400-700 · Bold (heavier 700 master, D=52)",
    },
}
DEFAULT_VARIANT = "standard"
VF_D = VARIANTS[DEFAULT_VARIANT]["vf_d"]       # 兼容旧脚本/文档引用
OUT_NAME = VARIANTS[DEFAULT_VARIANT]["out_name"]

MERGE_PATH = os.path.join(WORK_DIR, "merge", "Roboto-Regular.ttf")


def vf_paths(variant=DEFAULT_VARIANT):
    """返回某分支的 (vf_dir, master-400, master-700, VF) 路径。"""
    v = VARIANTS[variant]
    d = os.path.join(WORK_DIR, v["vf_subdir"])
    return d, os.path.join(d, "master-400.ttf"), os.path.join(d, "master-700.ttf"), os.path.join(d, "Roboto-Regular-VF.ttf")


VF_PATH = vf_paths(DEFAULT_VARIANT)[3]