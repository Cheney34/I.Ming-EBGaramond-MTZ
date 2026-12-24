#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""03 · 用 work/vf 里的 wght 400–700 可变字体出 MTZ（v2.2，粗体滑块可调 + bbox 缩回 + 700 加粗）。

- fonts/Roboto-Regular.ttf  → work/vf/Roboto-Regular-VF.ttf
- description.xml            → <fontWeight> 与 fvar 命名实例一致（WEIGHTS）
- preview                    → 原 4 页（400）+ 第 5 页「字重阶梯」400–700
"""
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DIST_DIR, WORK_DIR, VERSION, WEIGHTS, TITLE, AUTHOR, VF_PATH
from build_mtz import make_previews, pack_mtz

VF = VF_PATH
STAGE = os.path.join(WORK_DIR, "mtz-vf")
OUT = os.path.join(DIST_DIR, "I.Ming-Garamond_v%s.mtz" % VERSION)
os.makedirs(DIST_DIR, exist_ok=True)

DESC_ZH = "一点明体 8.10（传承字形）· 西文 EB Garamond · 可变字重 wght 400–700"
DESC_EN = "I.Ming 8.10 (inherited glyphs) · EB Garamond Latin · variable wght 400-700"


def build_xml():
    weights = ",".join(str(w) for w in WEIGHTS)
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
""" % (TITLE, TITLE, TITLE, AUTHOR, AUTHOR, AUTHOR, AUTHOR, AUTHOR, AUTHOR,
       VERSION, weights, DESC_ZH, DESC_ZH, DESC_EN)


def weight_page(stage):
    """第 5 页：字重阶梯 400–700。"""
    def F(size, w):
        f = ImageFont.truetype(VF, size)
        f.set_variation_by_axes([w])
        return f

    im = Image.new("RGB", (1080, 1920), "white")
    d = ImageDraw.Draw(im)
    d.text((72, 96), "字重阶梯", font=F(76, 400), fill="#111")
    d.text((72, 208), "wght 400–700", font=F(76, 400), fill="#111")
    d.text((72, 330), "可变字体 · 系统「字体粗细」滑块无级调节", font=F(30, 400), fill="#b3b3b3")
    d.line((72, 392, 1008, 392), fill="#ededed", width=2)

    y = 440
    for w in WEIGHTS:
        d.text((72, y + 14), "wght %d" % w, font=F(26, 400), fill="#b3b3b3")
        d.text((200, y), "永和九年，岁在癸丑。", font=F(56, w), fill="#111")
        d.text((200, y + 66), "Aa Bb 0123456789 — I.Ming × EB Garamond", font=F(40, w), fill="#1a1a1a")
        y += 150
    d.line((72, y + 10, 1008, y + 10), fill="#ededed", width=2)
    d.text((72, y + 44), "拖不动滑块时：确认装的是 v2.2（fvar wght 400–700），重启一次再试。",
           font=F(28, 400), fill="#b3b3b3")
    d.text((72, 1740), "I.Ming 8.10 × EB Garamond  ·  MTZ v2.2  ·  variable", font=F(26, 400), fill="#c2c2c2")
    im.save(os.path.join(stage, "preview", "preview_fonts_4.jpg"), quality=93)


def main():
    assert os.path.exists(VF), VF
    if os.path.isdir(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(os.path.join(STAGE, "fonts"))
    os.makedirs(os.path.join(STAGE, "preview"))
    shutil.copyfile(VF, os.path.join(STAGE, "fonts", "Roboto-Regular.ttf"))

    make_previews(STAGE, VF)
    weight_page(STAGE)
    with open(os.path.join(STAGE, "description.xml"), "w", encoding="utf-8") as f:
        f.write(build_xml())

    pack_mtz(STAGE, OUT, VERSION)
    print("mtz -> %s  %.1f MB" % (OUT, os.path.getsize(OUT) / 1048576))


if __name__ == "__main__":
    main()