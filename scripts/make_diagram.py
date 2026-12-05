#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the brand architecture diagram (SVG + PNG) for S1-BRAND-012.

Pure-Python deterministic generator:
  - SVG written as text
  - PNG drawn with Pillow (isolated venv: D:/tmp/delivery-venvs/2303)

Usage:
  python scripts/make_diagram.py            # writes deliverables/diagram.svg + diagram.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ---- data (single source: data/manifest.json) ----
DATA = json.loads((ROOT / "data" / "manifest.json").read_text(encoding="utf-8"))
NODES = {n["node_id"]: n for n in DATA["nodes"]}

COMBO = {nid: f"会员空间平台·{NODES[nid]['name']}" for nid in
         ("N2", "N3", "N4", "N5", "N6", "N7")}

# ---- geometry (shared by SVG and PNG) ----
W, H = 1280, 660
L1 = (440, 70, 840, 140)          # x0,y0,x1,y1
L2_Y0, L2_Y1, L2_W, L2_GAP = 250, 320, 170, 22
L2_X0 = (W - (6 * L2_W + 5 * L2_GAP)) // 2
L3_Y0, L3_Y1 = 460, 530

L2_CX = {}
for i, nid in enumerate(("N2", "N3", "N4", "N5", "N6", "N7")):
    L2_CX[nid] = L2_X0 + i * (L2_W + L2_GAP) + L2_W // 2

FILLS = {"L1": "#EAF2FB", "L2": "#F5F5F5", "L3": "#FFF7E6"}
STROKES = {"L1": "#1A5FB4", "L2": "#666666", "L3": "#D48806"}


def l3_box(nid: str) -> tuple[int, int, int, int]:
    cx = L2_CX[NODES[nid]["parent_id"]]
    return (cx - 95, L3_Y0, cx + 95, L3_Y1)


# ---------- SVG ----------
def svg_text(x, y, s, size, anchor="middle", weight="normal", fill="#111111"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{fill}" '
            f'font-family="Microsoft YaHei, PingFang SC, sans-serif">{s}</text>')


def build_svg() -> str:
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
         svg_text(W // 2, 38, "会员空间平台 · 品牌架构图（主品牌—栏目—产品）", 20, weight="bold")]
    # relation lines first (under boxes)
    for nid, cx in L2_CX.items():
        p.append(f'<line x1="640" y1="{L1[3]}" x2="{cx}" y2="{L2_Y0}" '
                 f'stroke="#888888" stroke-width="1.5"/>')
    for nid, label in (("N9", "资源大厅匹配"), ("N8", "学院课程库")):
        cx = L2_CX[NODES[nid]["parent_id"]]
        p.append(f'<line x1="{cx}" y1="{L2_Y1}" x2="{cx}" y2="{L3_Y0}" '
                 f'stroke="#888888" stroke-width="1.5" stroke-dasharray="4 3"/>')
    p.append(svg_text(660, 195, "owned_by（主品牌 → 栏目）", 12, anchor="start", fill="#666666"))
    p.append(svg_text(660, 415, "sub_of（栏目 → 产品，虚线）", 12, anchor="start", fill="#666666"))
    # L1
    p.append(f'<rect x="{L1[0]}" y="{L1[1]}" width="{L1[2]-L1[0]}" height="{L1[3]-L1[1]}" '
             f'rx="8" fill="{FILLS["L1"]}" stroke="{STROKES["L1"]}" stroke-width="2"/>')
    p.append(svg_text(640, 100, "会员空间平台", 24, weight="bold"))
    p.append(svg_text(640, 126, "主品牌 · Membership Space Platform", 13, fill="#555555"))
    # L2
    for nid in ("N2", "N3", "N4", "N5", "N6", "N7"):
        cx = L2_CX[nid]; x0 = cx - L2_W // 2
        p.append(f'<rect x="{x0}" y="{L2_Y0}" width="{L2_W}" height="{L2_Y1-L2_Y0}" '
                 f'rx="6" fill="{FILLS["L2"]}" stroke="{STROKES["L2"]}" stroke-width="1.5"/>')
        p.append(svg_text(cx, L2_Y0 + 28, NODES[nid]["name"], 17, weight="bold"))
        p.append(svg_text(cx, L2_Y0 + 50, NODES[nid]["role_en"], 12, fill="#777777"))
        p.append(svg_text(cx, L2_Y1 + 20, COMBO[nid], 13, fill="#333333"))
    # L3
    for nid, gloss in (("N9", "Resource Hall Match"), ("N8", "Academy Course Library")):
        x0, y0, x1, y1 = l3_box(nid); cx = (x0 + x1) // 2
        p.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" '
                 f'rx="6" fill="{FILLS["L3"]}" stroke="{STROKES["L3"]}" stroke-width="1.5"/>')
        p.append(svg_text(cx, y0 + 28, NODES[nid]["name"], 16, weight="bold"))
        p.append(svg_text(cx, y0 + 50, f"产品 · {gloss}", 11, fill="#777777"))
    # legend
    lg_y = 585
    p.append(svg_text(80, lg_y, "图例：", 13, anchor="start", weight="bold"))
    items = [("主品牌（L1）", FILLS["L1"], STROKES["L1"]), ("栏目（L2）", FILLS["L2"], STROKES["L2"]),
             ("产品（L3）", FILLS["L3"], STROKES["L3"])]
    lx = 140
    for name, fl, st in items:
        p.append(f'<rect x="{lx}" y="{lg_y-13}" width="18" height="18" rx="3" '
                 f'fill="{fl}" stroke="{st}"/>')
        p.append(svg_text(lx + 26, lg_y, name, 13, anchor="start"))
        lx += 26 + len(name) * 14 + 40
    p.append('</svg>')
    return "\n".join(p)


# ---------- PNG ----------
def build_png() -> None:
    from PIL import Image, ImageDraw, ImageFont

    def font(size, bold=False):
        path = "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            return ImageFont.truetype("C:/Windows/Fonts/simhei.ttf", size)

    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    def ctext(cx, cy, s, f, fill="#111111"):
        box = d.textbbox((0, 0), s, font=f)
        d.text((cx - (box[2] - box[0]) / 2 - box[0], cy - (box[3] - box[1]) / 2 - box[1]),
               s, font=f, fill=fill)

    f_title, f_l1, f_sub = font(20, True), font(24, True), font(13)
    f_l2, f_gloss, f_combo, f_l3, f_leg = font(17, True), font(12), font(13), font(16, True), font(13, True)

    d.text(((W - d.textbbox((0, 0), "x", font=f_title)[2]) // 2, 24),
           "会员空间平台 · 品牌架构图（主品牌—栏目—产品）", font=f_title, fill="black")

    for cx in L2_CX.values():                      # relation lines
        d.line([(640, L1[3]), (cx, L2_Y0)], fill="#888888", width=2)
    for nid in ("N9", "N8"):
        cx = L2_CX[NODES[nid]["parent_id"]]
        for yy in range(L2_Y1, L3_Y0, 8):
            d.line([(cx, yy), (cx, min(yy + 4, L3_Y0))], fill="#888888", width=2)
    d.text((660, 185), "owned_by（主品牌 → 栏目）", font=f_sub, fill="#666666")
    d.text((660, 405), "sub_of（栏目 → 产品，虚线）", font=f_sub, fill="#666666")

    def box(b, fill, stroke, width=2):
        d.rounded_rectangle(b, radius=8, fill=fill, outline=stroke, width=width)

    box(L1, FILLS["L1"], STROKES["L1"])
    ctext(640, 95, "会员空间平台", f_l1)
    ctext(640, 125, "主品牌 · Membership Space Platform", f_sub, "#555555")

    for nid in ("N2", "N3", "N4", "N5", "N6", "N7"):
        cx = L2_CX[nid]; x0 = cx - L2_W // 2
        box((x0, L2_Y0, x0 + L2_W, L2_Y1), FILLS["L2"], STROKES["L2"], 2)
        ctext(cx, L2_Y0 + 25, NODES[nid]["name"], f_l2)
        ctext(cx, L2_Y0 + 48, NODES[nid]["role_en"], f_gloss, "#777777")
        ctext(cx, L2_Y1 + 18, COMBO[nid], f_combo, "#333333")

    for nid, gloss in (("N9", "Resource Hall Match"), ("N8", "Academy Course Library")):
        x0, y0, x1, y1 = l3_box(nid); cx = (x0 + x1) // 2
        box((x0, y0, x1, y1), FILLS["L3"], STROKES["L3"])
        ctext(cx, y0 + 25, NODES[nid]["name"], f_l3)
        ctext(cx, y0 + 48, f"产品 · {gloss}", f_gloss, "#777777")

    d.text((80, 575), "图例：", font=f_leg, fill="black")
    lx = 140
    for name, fl, st in (("主品牌（L1）", FILLS["L1"], STROKES["L1"]),
                         ("栏目（L2）", FILLS["L2"], STROKES["L2"]),
                         ("产品（L3）", FILLS["L3"], STROKES["L3"])):
        d.rounded_rectangle((lx, 565, lx + 18, 583), radius=3, fill=fl, outline=st, width=2)
        d.text((lx + 26, 568), name, font=f_sub, fill="black")
        lx += 26 + int(d.textlength(name, font=f_sub)) + 40

    img.save(ROOT / "deliverables" / "diagram.png")


if __name__ == "__main__":
    svg = build_svg()
    (ROOT / "deliverables" / "diagram.svg").write_text(svg, encoding="utf-8")
    build_png()
    print("OK: deliverables/diagram.svg + deliverables/diagram.png written")
