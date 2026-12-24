#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""03 · 用 work/vf 里的 wght 400–700 可变字体出 MTZ（v2.4 双分支：标准版 / 粗版）。

- 标准版 standard：沿用 v2.2（D=42.6）→ dist/I.Ming-Garamond_v2.4_Standard.mtz
- 粗版   bold    ：整条轴更重（400=标准版700，700=D70/限幅0.65/EBG800）→ dist/I.Ming-Garamond_v2.4_Bold.mtz
- fonts/Roboto-Regular.ttf  → 对应分支的 work/vf*/Roboto-Regular-VF.ttf
- description.xml            → <fontWeight> 与 fvar 命名实例一致（WEIGHTS）
- preview                    → 原 4 页（400）+ 第 5 页「字重阶梯」400–700
"""
import argparse
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (DIST_DIR, WORK_DIR, VERSION, WEIGHTS, AUTHOR,
                    VARIANTS, DEFAULT_VARIANT, vf_paths)
from build_mtz import make_previews, pack_mtz

os.makedirs(DIST_DIR, exist_ok=True)


def build_xml(variant):
    v = VARIANTS[variant]
    weights = ",".join(str(w) for w in WEIGHTS)
    title = v["title"]
    return """<?xml version="1.0" encoding="UTF-8"?>
<MIUI-Theme>
  <title>%s</title>
  <titles>
    <zh_CN>%s</zh_CN>
    <en_US>%s</en_US>
  </titles>
  <author>%s</author>
  <authors>
    <zh_CN>%s</zh_CN>
    <en_US>%s</en_US>
  </authors>
  <designer>%s</designer>
  <designers>
    <zh_CN>%s</zh_CN>
    <en_US>%s</en_US>
  </designers>
  <version>%s</version>
  <uiVersion>10</uiVersion>
  <fontWeight>%s</fontWeight>
  <description>%s</description>
  <descriptions>
    <zh_CN>%s</zh_CN>
    <en_US>%s</en_US>
  </descriptions>
</MIUI-Theme>
""" % (title, title, title, AUTHOR, AUTHOR, AUTHOR, AUTHOR, AUTHOR, AUTHOR,
       VERSION, weights, v["desc_zh"], v["desc_zh"], v["desc_en"])


def weight_page(stage, vf, variant):
    """第 5 页：字重阶梯 400–700。"""
    v = VARIANTS[variant]

    def F(size, w):
        f = ImageFont.truetype(vf, size)
        f.set_variation_by_axes([w])
        return f

    im = Image.new("RGB", (1080, 1920), "white")
    d = ImageDraw.Draw(im)
    d.text((72, 96), "字重阶梯", font=F(76, 400), fill="#111")
    d.text((72, 208), "wght 400–700", font=F(76, 400), fill="#111")
    sub = "v%s %s · 系统「字体粗细」滑块无级调节（700 档外扩 D=%s）" % (VERSION, v["label"], v["vf_d"])
    d.text((72, 330), sub, font=F(28, 400), fill="#b3b3b3")
    d.line((72, 392, 1008, 392), fill="#ededed", width=2)

    y = 440
    for w in WEIGHTS:
        d.text((72, y + 14), "wght %d" % w, font=F(26, 400), fill="#b3b3b3")
        d.text((200, y), "永和九年，岁在癸丑。", font=F(56, w), fill="#111")
        d.text((200, y + 66), "Aa Bb 0123456789 — I.Ming × EB Garamond", font=F(40, w), fill="#1a1a1a")
        y += 150
    d.line((72, y + 10, 1008, y + 10), fill="#ededed", width=2)
    d.text((72, y + 44), "拖不动滑块时：确认装的是 v%s %s（fvar wght 400–700），重启一次再试。" % (VERSION, v["label"]),
           font=F(28, 400), fill="#b3b3b3")
    d.text((72, 1740), "I.Ming 8.10 × EB Garamond  ·  MTZ v%s %s  ·  variable" % (VERSION, v["label"]),
           font=F(26, 400), fill="#c2c2c2")
    im.save(os.path.join(stage, "preview", "preview_fonts_4.jpg"), quality=93)


def pack_variant(variant):
    v = VARIANTS[variant]
    vf = vf_paths(variant)[3]
    assert os.path.exists(vf), vf
    stage = os.path.join(WORK_DIR, "mtz-%s" % variant)
    out = os.path.join(DIST_DIR, v["out_name"])
    if os.path.isdir(stage):
        shutil.rmtree(stage)
    os.makedirs(os.path.join(stage, "fonts"))
    os.makedirs(os.path.join(stage, "preview"))
    shutil.copyfile(vf, os.path.join(stage, "fonts", "Roboto-Regular.ttf"))

    make_previews(stage, vf)
    weight_page(stage, vf, variant)
    with open(os.path.join(stage, "description.xml"), "w", encoding="utf-8") as f:
        f.write(build_xml(variant))

    pack_mtz(stage, out, VERSION)
    print("mtz -> %s  %.1f MB" % (out, os.path.getsize(out) / 1048576))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=sorted(VARIANTS), default=DEFAULT_VARIANT,
                    help="standard=标准版(D=42.6) / bold=粗版(D=70, 限幅0.65, EBG800)")
    a = ap.parse_args()
    pack_variant(a.variant)


if __name__ == "__main__":
    main()