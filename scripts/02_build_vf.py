#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""02 · 把静态合并字体（I.Ming 8.10 Regular + EB Garamond 400）升级为 wght 400–700 可变字体。

为什么：小米的「字体粗细」滑块靠字体里 fvar/gvar 的 wght 轴做无级插值；
v1.0 的静态单字重没有 fvar，滑块就调不动。

两个分支：
  standard（标准版，沿用 v2.2）：
    master 400 = work/merge/Roboto-Regular.ttf 原样
    master 700 = 拉丁 EBG 700 + 其余字形法线外扩 D=42.6（碰撞限幅 0.45）
  bold（粗版，v2.4 起）：
    master 400 = 标准版 700（同一份轮廓：D=42.6 / 限幅 0.45 / 西文 EBG 700）
    master 700 = 拉丁 EBG 800 + 其余字形法线外扩 D=70.0（碰撞限幅 0.65）
    → 同一 wght 下粗版全程比标准版粗；700 档额外再重一档

designspace wght 400..700（默认 400）→ varLib.build → fvar / gvar / HVAR / STAT

用法（在仓库根目录）:
    python3 scripts/02_build_vf.py                    # 标准版（D=42.6）→ work/vf/Roboto-Regular-VF.ttf
    python3 scripts/02_build_vf.py --variant bold     # 粗版（D=70, 限幅 0.65, EBG800）→ work/vf-bold/Roboto-Regular-VF.ttf
    python3 scripts/02_build_vf.py --masters          # 只生成 master 文件（调试）
"""
import argparse
import os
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
import synth
from synth import glyph_geometry, offset_points

BASE = MERGE_PATH                              # work/merge/Roboto-Regular.ttf（01 的产物）
EBVF = os.path.join(SRC_DIR, "EBGaramond-VF.ttf")

OUT = M400 = M700 = VF = None
VARIANT = DEFAULT_VARIANT
D = None
CLEARANCE = None
W_MIN, W_DEF, W_MAX = VF_MIN, VF_DEF, VF_MAX


def configure(variant=DEFAULT_VARIANT):
    """按分支设置输出目录、700 档外扩量、碰撞限幅。"""
    global OUT, M400, M700, VF, D, CLEARANCE, VARIANT
    VARIANT = variant
    v = VARIANTS[variant]
    OUT, M400, M700, VF = vf_paths(variant)
    D = v["vf_d"]
    CLEARANCE = v["vf_clearance"]


def _bounds(font, name):
    gs = font.getGlyphSet()
    bp = BoundsPen(gs); gs[name].draw(bp)
    return bp.bounds


def _replace_latin(target, base, eb, weight):
    """把 target 的拉丁/数字替换为 EB Garamond VF 在指定 wght 的真实字重。"""
    print("  EB Garamond axes:", [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in eb["fvar"].axes], flush=True)
    ebm = instantiateVariableFont(eb, {"wght": weight})
    cm_b, cm_e = base.getBestCmap(), ebm.getBestCmap()

    # 与 build_mtz.replace_latin 同一份目标清单
    cps = []
    for a, b in BLOCKS:
        for cp in range(a, b + 1):
            if cp in KEEP:
                continue
            if cp in cm_b and cp in cm_e:
                cps.append(cp)

    # scale：把 EBG 该档的 cap height（H 顶）对齐到 base 里 400 的 H 顶（=1464）
    im_H_top = _bounds(base, cm_b[ord("H")])[3]
    eb_H_top = _bounds(ebm, cm_e[ord("H")])[3]
    scale = im_H_top / eb_H_top
    print("  H top: base %d, EBG%d %d -> scale %.5f" % (im_H_top, weight, eb_H_top, scale), flush=True)

    glyf, hmtx = target["glyf"], target["hmtx"]
    replaced, mismatch = set(), []
    for cp in cps:
        dn, mn = cm_b[cp], cm_e[cp]
        g0 = base["glyf"][dn]
        try:
            cb, ends, flg = ebm["glyf"][mn].getCoordinates(ebm["glyf"])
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
        # flags 只认 on-curve 位：EBG 首点可能带 0x40 (OVERLAP_SIMPLE)，原样搬会让 varLib 判 masters 不兼容
        if any((a & 1) != (b & 1) for a, b in zip(g0.flags, flg)):
            mismatch.append((hex(cp), "flags")); continue
        g.flags = bytearray(g0.flags)
        g.coordinates = GlyphCoordinates(
            [(int(round(x * scale)), int(round(y * scale))) for x, y in cb])
        g.program = Program()
        glyf[dn] = g
        g.recalcBounds(glyf)
        adv = int(round(ebm["hmtx"][mn][0] * scale))
        hmtx[dn] = (adv, g.xMin)
        replaced.add(dn)
    print("  latin glyphs -> EBG%d: %d, mismatched %d %s"
          % (weight, len(replaced), len(mismatch), mismatch[:6]), flush=True)
    return replaced


def _offset_with_clearance(geo_raw, dist, clearance):
    """用原始边界距离 + 指定 clearance 做一次外扩（不重复求几何）。"""
    lim = geo_raw.limits * clearance
    disp = geo_raw.normals * dist
    mag = np.hypot(disp[:, 0], disp[:, 1])
    over = mag > lim
    if over.any():
        scale = np.ones_like(mag)
        scale[over] = lim[over] / mag[over]
        disp = disp * scale[:, None]
    return geo_raw.points + disp


def _offset_glyph(glyf, hmtx, name, pts):
    g = glyf[name]
    g.coordinates = GlyphCoordinates([(int(round(x)), int(round(y))) for x, y in pts])
    g.recalcBounds(glyf)
    hmtx[name] = (hmtx[name][0], g.xMin)


COLON_CP = 0x3A        # ASCII 英文冒号
CJK_COLON_CP = 0xFF1A  # 中文全角冒号（参考中心）


def _center_ascii_colon(font):
    """把英文冒号垂直上移到与中文全角冒号相同的视觉中心。

    西文冒号默认贴着基线/x-height，和汉字混排时明显偏下；这里按每个 master 的
    全角冒号墨迹中心做对齐（不改变字宽、横向位置和字距对）。
    """
    cmap = font.getBestCmap()
    cn, rn = cmap.get(COLON_CP), cmap.get(CJK_COLON_CP)
    if not cn or not rn:
        return
    glyf = font["glyf"]
    g, ref = glyf[cn], glyf[rn]
    if g.numberOfContours <= 0 or ref.numberOfContours <= 0:
        return
    dy = int(round((ref.yMin + ref.yMax - g.yMin - g.yMax) / 2))
    g.coordinates = GlyphCoordinates([(x, y + dy) for x, y in g.coordinates])
    g.recalcBounds(glyf)
    print("  colon center: %s dy=%+d -> y-center %.1f (fullwidth colon %.1f)"
          % (cn, dy, (g.yMin + g.yMax) / 2, (ref.yMin + ref.yMax) / 2), flush=True)


def build_masters():
    """构建 master 文件。standard: 单 master-700；bold: 同一次几何遍历出两个 master。"""
    os.makedirs(OUT, exist_ok=True)
    base = TTFont(BASE)
    eb = TTFont(EBVF)

    if VARIANT == "standard":
        print("[1/2] 生成 master-700（D=%.1f, clearance=%.2f, EBG %d）..." % (D, CLEARANCE, VARIANTS[VARIANT]["vf_latin_weight"]), flush=True)
        m4 = TTFont(BASE)
        m7 = TTFont(BASE)
        replaced = _replace_latin(m7, base, eb, VARIANTS[VARIANT]["vf_latin_weight"])
        del eb

        synth.CLEARANCE = CLEARANCE
        glyf7, hmtx7 = m7["glyf"], m7["hmtx"]
        t0 = time.time(); n_done = 0
        names = m7.getGlyphOrder()
        for i, name in enumerate(names):
            if name in replaced or glyf7[name].numberOfContours <= 0:
                continue
            g0 = base["glyf"][name]
            geo = glyph_geometry(g0)
            if geo is None:
                continue
            pts = offset_points(geo, D)
            _offset_glyph(glyf7, hmtx7, name, pts)
            n_done += 1
            if n_done % 5000 == 0:
                el = time.time() - t0
                print("  offset %6d / ~%d  (%.0fs, %.1f glyph/s, eta %.0fs)"
                      % (n_done, len(names), el, n_done / el, el / n_done * (len(names) - i)), flush=True)
        _center_ascii_colon(m4)
        _center_ascii_colon(m7)
        stamp = int(time.time()) + 2082844800
        m4["head"].modified = stamp
        m4.save(M400, reorderTables=True)
        m7["head"].modified = stamp
        m7.save(M700, reorderTables=True)
        print("  master-400 -> %s  %.1f MB" % (M400, os.path.getsize(M400) / 1048576), flush=True)
        print("  master-700 -> %s  %.1f MB  (%.0fs)" % (M700, os.path.getsize(M700) / 1048576, time.time() - t0), flush=True)
        del base, m4, m7
        return

    # ── 粗版：master-400 = 标准版 700（D=42.6, 0.45, EBG700）；master-700 = D=70, 0.65, EBG800 ──
    print("[1/2] 生成粗版 master-400 / master-700（400=D42.6/0.45/EBG700，700=D%.1f/%.2f/EBG%d）..."
          % (D, CLEARANCE, VARIANTS[VARIANT]["vf_latin_weight"]), flush=True)
    m4 = TTFont(BASE)
    m7 = TTFont(BASE)
    replaced4 = _replace_latin(m4, base, eb, VARIANTS["standard"]["vf_latin_weight"])
    replaced7 = _replace_latin(m7, base, eb, VARIANTS[VARIANT]["vf_latin_weight"])
    del eb
    replaced = replaced4 | replaced7

    d4 = VARIANTS["standard"]["vf_d"]
    c4 = VARIANTS["standard"]["vf_clearance"]
    glyf4, hmtx4 = m4["glyf"], m4["hmtx"]
    glyf7, hmtx7 = m7["glyf"], m7["hmtx"]

    # 原始边界距离（clearance=1.0）求一次，按两个分支各自的 clearance 分别缩放
    synth.CLEARANCE = 1.0
    t0 = time.time(); n_done = 0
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
        _offset_glyph(glyf4, hmtx4, name, _offset_with_clearance(geo, d4, c4))
        _offset_glyph(glyf7, hmtx7, name, _offset_with_clearance(geo, D, CLEARANCE))
        n_done += 1
        if n_done % 5000 == 0:
            el = time.time() - t0
            print("  offset %6d / ~%d  (%.0fs, %.1f glyph/s, eta %.0fs)"
                  % (n_done, len(names), el, n_done / el, el / n_done * (len(names) - i)), flush=True)

    _center_ascii_colon(m4)
    _center_ascii_colon(m7)
    stamp = int(time.time()) + 2082844800
    m4["head"].modified = stamp
    m4.save(M400, reorderTables=True)
    m7["head"].modified = stamp
    m7.save(M700, reorderTables=True)
    print("  master-400 -> %s  %.1f MB" % (M400, os.path.getsize(M400) / 1048576), flush=True)
    print("  master-700 -> %s  %.1f MB  (%.0fs)" % (M700, os.path.getsize(M700) / 1048576, time.time() - t0), flush=True)
    del base, m4, m7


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

    if VARIANT == "bold":
        # 粗版默认 400 档 = 标准版 700（EBG700 的变音符号略越过 2045）；
        # Android includeFontPadding 读 head bbox，必须保持标准版（= merge 基字体）的 2045 / -650 以免文字下沉。
        ref = TTFont(BASE, lazy=True)["head"]
        vf["head"].xMin, vf["head"].xMax = ref.xMin, ref.xMax
        vf["head"].yMin, vf["head"].yMax = ref.yMin, ref.yMax
        vf.recalcBBoxes = False
    vf["head"].modified = int(time.time()) + 2082844800
    vf.save(VF, reorderTables=True)
    print("  VF -> %s  %.1f MB  head bbox x %d..%d y %d..%d"
          % (VF, os.path.getsize(VF) / 1048576, vf["head"].xMin, vf["head"].xMax, vf["head"].yMin, vf["head"].yMax), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=sorted(VARIANTS), default=DEFAULT_VARIANT,
                    help="standard=标准版(D=42.6) / bold=粗版(D=70, 限幅0.65, EBG800)")
    ap.add_argument("--masters", action="store_true", help="只生成 master 文件就退出")
    a = ap.parse_args()
    configure(a.variant)
    print("variant=%s  D=%s  clearance=%s  out=%s" % (a.variant, D, CLEARANCE, VF), flush=True)
    if a.masters or not os.path.exists(M400) or not os.path.exists(M700):
        build_masters()
    if not a.masters:
        build_vf()


if __name__ == "__main__":
    main()
