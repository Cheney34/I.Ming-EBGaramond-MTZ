#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""I.Ming 8.10 × EB Garamond -> 小米 MTZ 主题字体包 · 第 1 步：静态合并

参考 chiron-apple-emoji/chiron-font 的构建链（build_v5.py 的西文替换 + fix_metrics.py
的三套垂直度量对齐 + build_v6.py 的 description.xml / 预览图 / MTZ 打包），
把 I.Ming 的西文、数字、半角标点换成 EB Garamond，产出静态合并字体 work/merge/Roboto-Regular.ttf，
供 02_build_vf.py 升级为 wght 400–700 可变字体。

用法（在仓库根目录）:
    python3 scripts/01_fetch_sources.py     # 先下源字体到 src/
    python3 scripts/build_mtz.py            # 只产出 work/merge/Roboto-Regular.ttf
    python3 scripts/build_mtz.py --static-mtz   # （旧路线）再打一份静态 -static.mtz

流程:
    src/I.Ming-8.10.ttf (upem 2048, 60597 glyphs, 传承字形)
        + src/EBGaramond-VF.ttf (wght 400 default, upem 1000)
        -> 拉丁/数字/西文标点按 cap height 等比缩放 2.242 后替换进 I.Ming
        -> 移植 EB Garamond 的 GPOS kern 字距对（仅 ASCII + Latin-1，类距格式）
        -> 垂直度量对齐（行高 1.326 em = MiSans 同款总行高，字框中心对齐数字中心）
        -> work/merge/Roboto-Regular.ttf
        -> （可选）work/mtz/{fonts,preview,description.xml} -> dist/I.Ming-Garamond_v2.0-static.mtz
"""
import argparse
import os
import shutil
import sys
import time
import zipfile

from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (SRC_DIR, WORK_DIR, DIST_DIR, IM_PATH, EB_PATH, VERSION,
                    TITLE, AUTHOR, BLOCKS, KEEP, KERN_BLOCKS, LINE_TOTAL_EM)


# ── 工具 ────────────────────────────────────────────────────────────────────

def glyph_bounds(glyphset, gname):
    pen = BoundsPen(glyphset)
    glyphset[gname].draw(pen)
    return pen.bounds


# ── 1. 合并：EB Garamond 拉丁替换进 I.Ming ───────────────────────────────────

def replace_latin(im, eb):
    """把 im 的拉丁/数字/西文标点字形换成 eb 的轮廓（按 cap height 等比缩放）。"""
    im_upem, eb_upem = im["head"].unitsPerEm, eb["head"].unitsPerEm
    im_cmap, eb_cmap = im.getBestCmap(), eb.getBestCmap()
    im_gs, eb_gs = im.getGlyphSet(), eb.getGlyphSet()

    im_H = glyph_bounds(im_gs, im_cmap[ord("H")])
    eb_H = glyph_bounds(eb_gs, eb_cmap[ord("H")])
    # cap top（基线为 0），同 build_v5.py 的 bb("H")[3]
    scale = im_H[3] / eb_H[3]
    print("cap height: I.Ming H top=%d  EBG H top=%d  scale=%.5f (upem %d / %d)"
          % (im_H[3], eb_H[3], scale, im_upem, eb_upem))

    glyf, hmtx = im["glyf"], im["hmtx"]
    done, skipped, tight = [], [], []
    for a, b in BLOCKS:
        for cp in range(a, b + 1):
            if cp in KEEP:
                continue
            if cp not in im_cmap or cp not in eb_cmap:
                continue
            dn, mn = im_cmap[cp], eb_cmap[cp]
            try:
                # 同 build_v5.py coords_of(): getCoordinates 会把复合字形展开成逐点坐标
                cb, ends, flg = eb["glyf"][mn].getCoordinates(eb["glyf"])
            except Exception as e:  # noqa
                skipped.append((hex(cp), str(e)[:40]))
                continue
            if not len(cb):
                skipped.append((hex(cp), "empty"))
                continue
            g = Glyph()
            g.name = dn
            g.numberOfContours = len(ends)
            g.endPtsOfContours = list(ends)
            g.flags = bytearray(flg)
            g.coordinates = GlyphCoordinates(
                [(int(round(x * scale)), int(round(y * scale))) for x, y in cb])
            g.program = Program()
            glyf[dn] = g
            g.recalcBounds(glyf)
            adv = int(round(eb["hmtx"][mn][0] * scale))
            hmtx[dn] = (adv, g.xMin)
            if g.numberOfContours and (g.xMax > adv + 2 or g.xMin < -2):
                tight.append((chr(cp), g.xMin, g.xMax, adv))
            done.append(cp)

    print("replaced %d code points, skipped %d %s, ink-outside-adv %d %s"
          % (len(done), len(skipped), skipped[:5], len(tight), tight[:6]))
    return scale, done


# ── 2. 字距：移植 EB Garamond 的 kern 到 I.Ming 的 GPOS ─────────────────────

def port_kerning(im, eb, scale):
    """把 EB Garamond kern 特性的成对字距（ASCII + Latin-1）搬进 I.Ming 的 GPOS。

    只做有 XAdvance 的配对，值按 scale 放大后取整，用 class-based PairPos(format 2)
    写成一个新 lookup，追加到 I.Ming 现有 kern 特性的 LookupListIndex 末尾。
    """
    from fontTools.ttLib.tables import otTables as ot
    from fontTools.otlLib.builder import buildPairPosClassesSubtable, buildValue

    gp = eb["GPOS"].table
    kern_lookups = []
    for fr in gp.FeatureList.FeatureRecord:
        if fr.FeatureTag == "kern":
            kern_lookups.extend(fr.Feature.LookupListIndex)
    kern_lookups = sorted(set(kern_lookups))

    # ── 把 EBG 的每个 kern lookup 读成可查询的 Python 结构 ──
    class Lookup:
        def __init__(self, lk):
            self.subs = []
            raw = [st.ExtSubTable for st in lk.SubTable] if lk.LookupType == 9 else list(lk.SubTable)
            for st in raw:
                fmt = getattr(st, "Format", None)
                if fmt == 1:
                    d = {}
                    for i, g1 in enumerate(st.Coverage.glyphs):
                        for pv in st.PairSet[i].PairValueRecord:
                            v = (pv.Value1.XAdvance
                                 if pv.Value1 is not None and getattr(pv.Value1, "XAdvance", None)
                                 else 0)
                            d[(g1, pv.SecondGlyph)] = v or 0
                    self.subs.append(("f1", d))
                elif fmt == 2:
                    cd1, cd2 = st.ClassDef1.classDefs, st.ClassDef2.classDefs
                    cov = set(st.Coverage.glyphs)
                    mat = []
                    for row in st.Class1Record:
                        mat.append([(cr.Value1.XAdvance
                                     if cr.Value1 is not None and getattr(cr.Value1, "XAdvance", None)
                                     else 0) or 0 for cr in row.Class2Record])
                    self.subs.append(("f2", cov, cd1, cd2, mat))
            self.kind = lk.LookupType

        def value(self, g1, g2):
            for sub in self.subs:
                if sub[0] == "f1":
                    d = sub[1]
                    if (g1, g2) in d:
                        return d[(g1, g2)]
                else:
                    _, cov, cd1, cd2, mat = sub
                    if g1 in cov:
                        return mat[cd1.get(g1, 0)][cd2.get(g2, 0)]
            return 0

    lookups = [Lookup(gp.LookupList.Lookup[i]) for i in kern_lookups]

    eb_cmap = eb.getBestCmap()
    im_glyphs = set(im.getGlyphOrder())
    cps = [cp for a, b in KERN_BLOCKS for cp in range(a, b + 1)
           if cp not in KEEP and cp in eb_cmap and cp in im.getBestCmap()]
    names = [eb_cmap[cp] for cp in cps if eb_cmap[cp] in im_glyphs]

    pairs = {}
    for g1 in names:
        for g2 in names:
            v = 0
            for lk in lookups:
                v = lk.value(g1, g2)
                if v:
                    break
            if v:
                vv = int(round(v * scale))
                if vv:
                    pairs[((g1,), (g2,))] = (buildValue({"XAdvance": vv}), None)
    print("kern pairs ported: %d (from %d candidate glyphs)" % (len(pairs), len(names)))
    if not pairs:
        return 0

    glyph_map = im.getReverseGlyphMap()
    st = buildPairPosClassesSubtable(pairs, glyph_map)

    gpos = im["GPOS"].table
    new_idx = len(gpos.LookupList.Lookup)
    lk = ot.Lookup()
    lk.LookupType = 2
    lk.LookupFlag = 0
    lk.SubTable = [st]
    lk.SubTableCount = 1
    gpos.LookupList.Lookup.append(lk)
    gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)

    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag == "kern":
            fr.Feature.LookupListIndex.append(new_idx)
            fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
    return len(pairs)


# ── 3. 垂直度量 ─────────────────────────────────────────────────────────────

def digit_center(font):
    """0-9 的墨迹中心（font units，相对基线向上为正）平均值。"""
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    cs = []
    for c in range(0x30, 0x3A):
        b = glyph_bounds(gs, cmap[c])
        cs.append((b[1] + b[3]) / 2)
    return sum(cs) / len(cs)


def fix_metrics(font):
    """对齐 hhea / OS2.typo / OS2.win 三套度量：字框中心 = 数字墨迹中心。"""
    upem = font["head"].unitsPerEm
    total = int(round(LINE_TOTAL_EM * upem))
    c = int(round(digit_center(font)))
    asc = (total + 2 * c) // 2
    desc = total - asc

    hh, os2 = font["hhea"], font["OS/2"]
    hh.ascent, hh.descent, hh.lineGap = asc, -desc, 0
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = asc, -desc, 0
    os2.usWinAscent, os2.usWinDescent = asc, desc
    return {"upem": upem, "total": total, "digit_center": c, "asc": asc, "desc": desc}


def fit_vertical_bbox(font):
    """把超出 [descent, ascent] 的字形缩回框内，让 head.yMin/yMax 落回 hhea 度量。

    Android/Skia 的 includeFontPadding 取的是字体的 bbox（head.yMax / yMin），不是 hhea：
    I.Ming 里 uni2E3A.vert（竖向二全长划线，yMax 2624）、U+3031/U+3032（yMax 2515 / yMin -1055）
    以及几个 EB Garamond 重音复合字（yMax 2070~2098）一旦超出 ascent 2045，
    所有 TextView 顶部就会多撑出 0.28 em（底部 0.19 em）→ 文字整体下沉、两行控件被撑出卡片。
    这里把这些字形等比缩回框内（保基线 / 居中的锚点按情况选），其余字形一个点不动。
    """
    glyf = font["glyf"]
    asc = font["hhea"].ascent
    desc = -font["hhea"].descent
    scaled = []
    for name in font.getGlyphOrder():
        g = glyf[name]
        if g.numberOfContours <= 0:
            continue
        ymax, ymin = g.yMax, g.yMin
        if ymax <= asc and ymin >= -desc:
            continue
        if ymax > asc and ymin < -desc:          # 上下都超：绕 bbox 中心缩
            cy = (ymax + ymin) / 2.0
            k = min((asc - cy) / (ymax - cy), (cy + desc) / (cy - ymin))
            b = cy * (1 - k)
        elif ymax > asc:                          # 只超上边：保基线缩 y
            k, b = asc / ymax, 0.0
        else:                                     # 只超下边：保基线缩 y
            k, b = desc / (-ymin), 0.0
        g.coordinates = GlyphCoordinates(
            [(int(round(x)), int(round(y * k + b))) for x, y in g.coordinates])
        g.recalcBounds(glyf)
        scaled.append((name, ymax, ymin, round(k, 4), g.yMax, g.yMin))
    print("  vertical bbox outliers scaled: %d" % len(scaled))
    for it in scaled:
        print("    %-22s y %5d..%5d  x%.3f -> y %5d..%5d" % it)
    return scaled



def report(tag, font):
    """"像 fix_metrics.py 一样打印度量和 32px/39px 单行居中模拟。"""
    hh, os2 = font["hhea"], font["OS/2"]
    upem = font["head"].unitsPerEm
    print("=== %s ===" % tag)
    print("  upem %d  glyphs %d  %s" % (upem, font["maxp"].numGlyphs,
          "VF" if "fvar" in font else "static"))
    print("  hhea asc %d desc %d gap %d" % (hh.ascent, hh.descent, hh.lineGap))
    print("  typo asc %d desc %d gap %d" % (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap))
    print("  win  asc %d desc %d" % (os2.usWinAscent, os2.usWinDescent))
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    gn = cmap.get(ord("0"))
    b = glyph_bounds(gs, gn)
    size, box = 32.0, 39.0
    k = size / upem
    top = -max(hh.ascent * k, os2.usWinAscent * k)
    bot = max(-hh.descent * k, os2.usWinDescent * k)
    baseline = (box - (bot - top)) / 2 - top
    gap_top = baseline - b[3] * k
    gap_bot = box - (baseline - b[1] * k)
    print("  数字 bbox %s adv %d" % (b, font["hmtx"][gn][0]))
    print("  32px 字 / 39px 框：顶留白 %.1fpx 底留白 %.1fpx 偏差 %+.1fpx"
          % (gap_top, gap_bot, (gap_top - gap_bot) / 2))
    print()


# ── 4. 预览图 / description.xml / MTZ ───────────────────────────────────────

def make_previews(stage, font_path):
    def F(size):
        return ImageFont.truetype(font_path, size)

    def page(tag, h1, h2, sub, lines, big=None, big_size=132, strips=None, foot=""):
        im = Image.new("RGB", (1080, 1920), "white")
        d = ImageDraw.Draw(im)
        d.text((72, 96), h1, font=F(76), fill="#111")
        d.text((72, 208), h2, font=F(76), fill="#111")
        d.text((72, 330), sub, font=F(30), fill="#b3b3b3")
        d.line((72, 392, 1008, 392), fill="#ededed", width=2)

        y = 448
        for txt, size in lines:
            f = F(size)
            while d.textlength(txt, font=f) > 936 and size > 20:
                size -= 2
                f = F(size)
            d.text((72, y), txt, font=f, fill="#1a1a1a")
            y += size + 34

        if big:
            d.line((72, y + 24, 1008, y + 24), fill="#ededed", width=2)
            y += 70
            d.text((72, y), big, font=F(big_size), fill="#111")
            y += big_size + 50

        if strips:
            y = max(y + 10, 1060)
            for label, txt, size in strips:
                d.text((72, y), label, font=F(26), fill="#b3b3b3")
                y += 44
                f = F(size)
                while d.textlength(txt, font=f) > 936 and size > 28:
                    size -= 2
                    f = F(size)
                d.text((72, y), txt, font=f, fill="#111")
                y += size + 56

        if foot:
            d.text((72, 1740), foot, font=F(26), fill="#c2c2c2")
        im.save(os.path.join(stage, "preview", tag + ".jpg"), quality=93)

    # 0 · 正文默认
    page("preview_fonts_0",
         "一点明体", "× EB Garamond",
         "传承字形 · 正文 Regular",
         [("人之初，性本善。性相近，习相远。", 42),
          ("苟不教，性乃迁。教之道，贵以专。", 42),
          ("The quick brown fox jumps over the lazy dog.", 40),
          ("天地玄黄，宇宙洪荒。日月盈昃，辰宿列张。", 42)],
         big="永 Aa 09", big_size=140,
         strips=[("传承字形", "骨 青 直 為 過 產 說 羽", 84),
                 ("全角标点", "，。、；：？！「」（）……", 66)],
         foot="I.Ming 8.10  ·  EB Garamond  ·  Regular")

    # 1 · 西文样张
    page("preview_fonts_1",
         "ABCDEFGHIJKLM", "NOPQRSTUVWXYZ",
         "EB Garamond · 西文与数字",
         [("abcdefghijklmnopqrstuvwxyz", 40),
          ("0123456789  $€£¥  ,.;:!?()[]{}", 40),
          ("“Good design is as little design as possible.”", 38),
          ("AVATAR  To  Wa  Yo  fi fl ff  —", 44)],
         big="Ag 09 12:30", big_size=120,
         strips=[("大写 · Capitals", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", 54),
                 ("小写与数字", "abcdefghijklmnopqrstuvwxyz 0123456789", 54)],
         foot="EB Garamond (SIL OFL 1.1)  ·  cap-height matched to I.Ming")

    # 2 · 中英混排
    page("preview_fonts_2",
         "一点明体", "× EB Garamond",
         "中英混排 · 标点与数字",
         [("Wi-Fi 6E · Bluetooth 5.3 · 5G SA/NSA", 40),
          ("2026年12月23日 星期三 21:30", 42),
          ("正在下载：I.Ming-8.10 (25.9 MB)…", 42),
          ("电量 85% · 已用 1.2 GB / 256 GB", 42)],
         big="85%  12:30", big_size=130,
         strips=[("标点", "，。、；：？！「」『』（）——……", 62),
                 ("简繁", "传承字形 · 舊字形 · 一點明體", 76)],
         foot="I.Ming 8.10 × EB Garamond  ·  Regular")

    # 3 · 标题与大小字
    page("preview_fonts_3",
         "紧急通知", "Chapter 12",
         "标题 · 大小字号",
         [("系统将于今晚 23:00 更新，请及时保存工作。", 44),
          ("Please save your work before updating.", 40),
          ("1,299.00  ¥88  −15%  No.7", 46),
          ("第 12 章 · 共 36 页 · 45 分钟", 42)],
         big="标题 Heading", big_size=110,
         strips=[("国风", "永 和 九 年 歲 在 癸 丑", 84),
                 ("标题用字", "通 知 公 告 说 明 須 知", 76)],
         foot="I.Ming 8.10 × EB Garamond  ·  MTZ v1.0")

    # 主题商店小预览图 285x74
    Image.open(os.path.join(stage, "preview", "preview_fonts_0.jpg")) \
        .resize((285, 507), Image.LANCZOS).crop((0, 100, 285, 174)) \
        .save(os.path.join(stage, "preview", "preview_fonts_small_0.png"))


def build_xml(version, desc_zh, desc_en):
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
  <fontWeight>400</fontWeight>
  <description>%s</description>
  <descriptions>
    <zh_CN>%s</zh_CN>
    <en_US>%s</en_US>
  </descriptions>
</MIUI-Theme>
""" % (TITLE, TITLE, TITLE, AUTHOR, AUTHOR, AUTHOR, AUTHOR, AUTHOR, AUTHOR,
       version, desc_zh, desc_zh, desc_en)


def pack_mtz(stage, out, version):
    if os.path.exists(out):
        os.remove(out)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for d0 in ("fonts/", "preview/"):
            zi = zipfile.ZipInfo(d0)
            zi.external_attr = 0o40755 << 16
            z.writestr(zi, b"")
        for root, _, files in os.walk(stage):
            for fn in sorted(files):
                full = os.path.join(root, fn)
                z.write(full, os.path.relpath(full, stage))
    return out


# ── main ────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default=VERSION)
    ap.add_argument("--out", default=None)
    ap.add_argument("--no-kern", action="store_true", help="不移植 EB Garamond 字距对")
    ap.add_argument("--stage", default=os.path.join(WORK_DIR, "mtz"))
    ap.add_argument("--static-mtz", action="store_true",
                    help="（旧路线）静态合并字体也打一份 -static.mtz；v2 起默认只产出合并字体")
    a = ap.parse_args()

    out = None
    if a.static_mtz:
        os.makedirs(DIST_DIR, exist_ok=True)
        out = a.out or os.path.join(DIST_DIR, "I.Ming-Garamond_v%s-static.mtz" % a.version)

    print("== 读取 ==")
    im = TTFont(IM_PATH)
    eb = TTFont(EB_PATH)
    report("I.Ming 原始度量", im)
    print("EB Garamond VF axes:", [(ax.axisTag, ax.minValue, ax.defaultValue, ax.maxValue)
                                   for ax in eb["fvar"].axes])

    print("== 1. 合并拉丁字形 ==")
    scale, done = replace_latin(im, eb)

    if not a.no_kern:
        print("== 2. 移植字距对 ==")
        port_kerning(im, eb, scale)

    print("== 3. 对齐垂直度量 ==")
    m = fix_metrics(im)
    print("  目标: 总行高 %(total)d (%(em).3f em), 数字中心 %(digit_center)d -> asc %(asc)d / desc -%(desc)d" % {
        **m, "total": m["total"], "em": m["total"] / m["upem"]})

    print("== 4. 把超界字形缩回 bbox（head.yMax/yMin 落回 hhea 度量） ==")
    fit_vertical_bbox(im)

    # 写合并字体
    merge_dir = os.path.join(WORK_DIR, "merge")
    os.makedirs(merge_dir, exist_ok=True)
    merged = os.path.join(merge_dir, "Roboto-Regular.ttf")
    im["head"].modified = int(time.time()) + 2082844800
    im.save(merged, reorderTables=True)
    print("merged -> %s  %.1f MB" % (merged, os.path.getsize(merged) / 1048576))

    # 复读校验
    chk = TTFont(merged, lazy=True)
    report("合并后度量", chk)
    print("cmap:", len(chk.getBestCmap()), " glyphs:", chk["maxp"].numGlyphs,
          " fvar:", "fvar" in chk)
    for ch in "Hx0永，A":
        b = glyph_bounds(chk.getGlyphSet(), chk.getBestCmap()[ord(ch)])
        print("  sample %s bbox %s adv %d" % (ch, b, chk["hmtx"][chk.getBestCmap()[ord(ch)]][0]))
    chk.close()

    if not a.static_mtz:
        print("\n静态合并字体就绪：%s\n下一步: python3 scripts/02_build_vf.py  ->  python3 scripts/03_pack_mtz.py" % merged)
        return

    # 暂存目录
    if os.path.isdir(a.stage):
        shutil.rmtree(a.stage)
    os.makedirs(os.path.join(a.stage, "fonts"))
    os.makedirs(os.path.join(a.stage, "preview"))
    shutil.copy(merged, os.path.join(a.stage, "fonts", "Roboto-Regular.ttf"))

    print("== 5. 预览图 / description.xml ==")
    make_previews(a.stage, merged)
    xml = build_xml(a.version,
                    "一点明体 8.10（传承字形）· 西文 EB Garamond · 静态 Regular",
                    "I.Ming 8.10 (inherited glyphs) · EB Garamond Latin · static Regular")
    with open(os.path.join(a.stage, "description.xml"), "w", encoding="utf-8") as f:
        f.write(xml)

    print("== 6. 打包 MTZ ==")
    pack_mtz(a.stage, out, a.version)
    print("mtz -> %s  %.1f MB" % (out, os.path.getsize(out) / 1048576))


if __name__ == "__main__":
    main()
