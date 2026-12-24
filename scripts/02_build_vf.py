#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""02 · 把静态合并字体（I.Ming 8.10 Regular + EB Garamond 400）升级为 wght 400–700 可变字体。

为什么：小米的「字体粗细」滑块靠字体里 fvar/gvar 的 wght 轴做无级插值；
v1.0 的静态单字重没有 fvar，滑块就调不动。

做法（两个 master）：
  master 400 = build/merge/Roboto-Regular.ttf 原样
  master 700 = 拉丁/数字（367 个替换码位）→ EB Garamond VF 实例化到 wght=700 的**真粗体**
               其余（CJK、假名、全角标点、希腊、西里尔、IPA…）→ synth.py 沿法线外扩 D 单位
               （碰撞限幅 clamp，避免细笔画并死、包围盒不变宽，字宽不变）
  designspace wght 400..700（默认 400）→ varLib.build → fvar / gvar / HVAR / STAT

用法（在仓库根目录）:
    python3 scripts/02_build_vf.py                    # 标准版（D=42.6）→ work/vf/Roboto-Regular-VF.ttf
    python3 scripts/02_build_vf.py --variant bold     # 粗版（D=52）  → work/vf-bold/Roboto-Regular-VF.ttf
    python3 scripts/02_build_vf.py --masters          # 只生成 master-700.ttf（调试）
"""
import argparse
import os
import shutil
import sys
import time

import numpy as np
from fontTools.designspaceLib import (DesignSpaceDocument, AxisDescriptor,
                                      SourceDescriptor, InstanceDescriptor)
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.varLib import build as varlib_build
from fontTools.varLib.instancer import instantiateVariableFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (SRC_DIR, BLOCKS, KEEP, WEIGHTS, VF_MIN, VF_DEF, VF_MAX,
                    MERGE_PATH, VARIANTS, DEFAULT_VARIANT, vf_paths)
from synth import glyph_geometry, offset_points

BASE = MERGE_PATH                              # work/merge/Roboto-Regular.ttf（01 的产物）
EBVF = os.path.join(SRC_DIR, "EBGaramond-VF.ttf")

OUT = M400 = M700 = VF = None
D = None
W_MIN, W_DEF, W_MAX = VF_MIN, VF_DEF, VF_MAX


def configure(variant=DEFAULT_VARIANT):
    """按分支设置输出目录与外扩量：standard=D42.6 / bold=D52。"""
    global OUT, M400, M700, VF, D
    OUT, M400, M700, VF = vf_paths(variant)
    D = VARIANTS[variant]["vf_d"]


def _bounds(font, name):
    gs = font.getGlyphSet()
    bp = BoundsPen(gs); gs[name].draw(bp)
    return bp.bounds


def build_masters():
    os.makedirs(OUT, exist_ok=True)
    print("[1/2] 生成 master-700 ...", flush=True)
    shutil.copyfile(BASE, M400)

    base = TTFont(BASE)
    m7 = TTFont(BASE)
    eb = TTFont(EBVF)
    print("  EB Garamond axes:", [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in eb["fvar"].axes], flush=True)
    eb7 = instantiateVariableFont(eb, {"wght": W_MAX})
    del eb
    cm_b, cm_e7 = base.getBestCmap(), eb7.getBestCmap()

    # 与 build_mtz.replace_latin 同一份目标清单
    cps = []
    for a, b in BLOCKS:
        for cp in range(a, b + 1):
            if cp in KEEP:
                continue
            if cp in cm_b and cp in cm_e7:
                cps.append(cp)

    # scale：把 EBG wght=700 的 cap height（H 顶）对齐到 base 里 400 的 H 顶（=1464）
    im_H_top = _bounds(base, cm_b[ord("H")])[3]
    eb7_H_top = _bounds(eb7, cm_e7[ord("H")])[3]
    scale7 = im_H_top / eb7_H_top
    print("  H top: base %d, EBG700 %d -> scale7 %.5f (400 时 %.5f)"
          % (im_H_top, eb7_H_top, scale7, scale7 * eb7_H_top / im_H_top), flush=True)

    glyf7, hmtx7 = m7["glyf"], m7["hmtx"]
    replaced, mismatch = set(), []
    for cp in cps:
        dn, mn = cm_b[cp], cm_e7[cp]
        g0 = base["glyf"][dn]
        try:
            cb, ends, flg = eb7["glyf"][mn].getCoordinates(eb7["glyf"])
        except Exception as e:  # noqa
            mismatch.append((hex(cp), str(e)[:30])); continue
        if g0.numberOfContours <= 0 or len(ends) == 0:
            mismatch.append((hex(cp), "empty", g0.numberOfContours)); continue
        if (g0.numberOfContours != len(ends)) or (list(g0.endPtsOfContours) != list(ends)) \
                or len(g0.coordinates) != len(cb):
            mismatch.append((hex(cp), g0.numberOfContours, len(ends), len(g0.coordinates), len(cb)))
            continue
        g = Glyph()
        g.name = dn
        g.numberOfContours = len(ends)
        g.endPtsOfContours = list(ends)
        # flags 只认 on-curve 位：EBG 700 的首点带 0x40 (OVERLAP_SIMPLE)，原样搬会让 varLib 判 masters 不兼容
        if any((a & 1) != (b & 1) for a, b in zip(g0.flags, flg)):
            mismatch.append((hex(cp), "flags")); continue
        g.flags = bytearray(g0.flags)
        g.coordinates = GlyphCoordinates(
            [(int(round(x * scale7)), int(round(y * scale7))) for x, y in cb])
        g.program = Program()
        glyf7[dn] = g
        g.recalcBounds(glyf7)
        adv = int(round(eb7["hmtx"][mn][0] * scale7))
        hmtx7[dn] = (adv, g.xMin)
        replaced.add(dn)
    print("  latin glyphs -> EBG700: %d, mismatched %d %s" % (len(replaced), len(mismatch), mismatch[:6]), flush=True)

    # 其余字形：法线外扩 D
    t0 = time.time()
    n_done = 0
    names = m7.getGlyphOrder()
    for i, name in enumerate(names):
        if name in replaced:
            continue
        g7 = glyf7[name]
        if g7.numberOfContours <= 0:
            continue
        g0 = base["glyf"][name]
        geo = glyph_geometry(g0)
        if geo is None:
            continue
        pts = offset_points(geo, D)
        g7.coordinates = GlyphCoordinates([(int(round(x)), int(round(y))) for x, y in pts])
        g7.recalcBounds(glyf7)
        adv = hmtx7[name][0]
        hmtx7[name] = (adv, g7.xMin)
        n_done += 1
        if n_done % 5000 == 0:
            el = time.time() - t0
            print("  offset %6d / ~%d  (%.0fs, %.1f glyph/s, eta %.0fs)"
                  % (n_done, len(names), el, n_done / el, el / n_done * (len(names) - i)), flush=True)

    m7["head"].modified = int(time.time()) + 2082844800
    m7.save(M700, reorderTables=True)
    print("  master-700 -> %s  %.1f MB  (%.0fs)" % (M700, os.path.getsize(M700) / 1048576, time.time() - t0), flush=True)
    del base, m7, eb7


def build_vf():
    print("[2/2] varLib.build ...", flush=True)
    t0 = time.time()
    ds = DesignSpaceDocument()
    ax = AxisDescriptor()
    ax.tag, ax.name = "wght", "Weight"
    ax.minimum, ax.default, ax.maximum = W_MIN, W_DEF, W_MAX
    ds.addAxis(ax)

    for w, sty, path in ((W_MIN, "Regular", M400), (W_MAX, "Bold", M700)):
        s = SourceDescriptor()
        s.path = path
        s.name = sty
        s.familyName = "I.Ming EB Garamond"
        s.styleName = sty
        s.location = {"Weight": w}
        ds.addSource(s)

    for w, sty in ((400, "Regular"), (450, "Book"), (500, "Medium"), (550, "DemiBold"),
                   (600, "SemiBold"), (650, "Bold"), (700, "Black")):
        inst = InstanceDescriptor()
        inst.familyName = "I.Ming EB Garamond"
        inst.styleName = sty
        inst.postScriptFontName = "IMing-EBGaramond-%s" % sty.replace(" ", "")
        inst.location = {"Weight": w}
        ds.addInstance(inst)

    vf, model, masters = varlib_build(ds)
    print("  varLib.build done in %.0fs" % (time.time() - t0), flush=True)

    # —— 后处理：度量/风格位/STAT ——
    os2 = vf["OS/2"]
    os2.usWeightClass = 400
    os2.fsSelection = (os2.fsSelection & ~0b100001) | 0b1000000   # 清 ITALIC/BOLD，置 REGULAR
    vf["head"].macStyle &= ~0b11

    # 家族名
    name = vf["name"]
    for rec in list(name.names):
        if rec.nameID in (1, 16):
            rec.string = "I.Ming EB Garamond"
        elif rec.nameID == 4:
            rec.string = "I.Ming EB Garamond Regular"
        elif rec.nameID == 6:
            rec.string = "IMing-EBGaramond-Regular"
        elif rec.nameID == 2 or rec.nameID == 17:
            rec.string = "Regular"

    buildStatTable(vf, [
        dict(tag="wght", name="Weight", ordering=0, values=[
            dict(value=400, name="Regular", flags=0x2),
            dict(value=450, name="Book"),
            dict(value=500, name="Medium"),
            dict(value=550, name="DemiBold"),
            dict(value=600, name="SemiBold"),
            dict(value=650, name="Bold"),
            dict(value=700, name="Black"),
        ]),
    ])

    vf["head"].modified = int(time.time()) + 2082844800
    vf.save(VF, reorderTables=True)
    print("  VF -> %s  %.1f MB" % (VF, os.path.getsize(VF) / 1048576), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=sorted(VARIANTS), default=DEFAULT_VARIANT,
                    help="standard=标准版(D=42.6) / bold=粗版(D=52)")
    ap.add_argument("--masters", action="store_true", help="只生成 master-700 就退出")
    a = ap.parse_args()
    configure(a.variant)
    print("variant=%s  D=%s  out=%s" % (a.variant, D, VF), flush=True)
    if a.masters or not os.path.exists(M400) or not os.path.exists(M700):
        build_masters()
    if not a.masters:
        build_vf()


if __name__ == "__main__":
    main()