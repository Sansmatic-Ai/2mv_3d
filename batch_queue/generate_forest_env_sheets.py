#!/usr/bin/env python3
"""Generate 40 stylized MMORPG forest/environment 4x2 turnaround sheets for 2mv-Turbo.

Output: batch_queue/forest_env/<name>_4x2.png (1600x900, #EDF0F4 studio background).
Top row: FRONT VIEW | LEFT PROFILE | RIGHT PROFILE | BACK VIEW (equal height, 0 deg tilt).
Bottom row: TOP VIEW | BOTTOM VIEW | 3/4 PERSPECTIVE | DETAIL CALLOUTS.
Layout follows docs/DEFAULT_MULTIVIEW_TEMPLATE.md and run_2mv_turbo_cpu.py's splitter.
"""
from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BG = (237, 240, 244)  # #EDF0F4
TREE_KINDS = {"oak", "birch", "maple", "willow", "blossom", "conifer", "snowconifer",
              "redwood", "cypress", "palm", "acacia", "mangrove", "dead", "bonsai"}
ROCK_KINDS = {"rock", "mossrock", "snowrock", "mesa", "basalt", "cobbles", "pillar",
              "arch", "columns", "cairn", "crystal", "menhir"}
FLORA_KINDS = {"stump", "log", "mushroom", "fern", "bamboo", "bush"}
OUT = (43, 47, 43)
SS = 2  # supersample
W, H = 1600 * SS, 900 * SS
CELL_W, TOP_H, BOT_H = 400 * SS, 450 * SS, 450 * SS

ASSETS = [
    # 14 trees
    ("01_env_tree_ancient_oak", "oak", ((88, 62, 40), (62, 112, 56), (86, 140, 68))),
    ("02_env_tree_silver_birch", "birch", ((206, 204, 192), (92, 136, 72), (128, 168, 92))),
    ("03_env_tree_autumn_maple", "maple", ((92, 60, 38), (196, 96, 38), (226, 146, 48))),
    ("04_env_tree_weeping_willow", "willow", ((84, 64, 44), (92, 132, 68), (126, 164, 86))),
    ("05_env_tree_cherry_blossom", "blossom", ((94, 62, 52), (206, 126, 152), (238, 176, 194))),
    ("06_env_tree_tall_pine", "conifer", ((76, 52, 36), (38, 86, 58), (58, 118, 72))),
    ("07_env_tree_snow_spruce", "snowconifer", ((72, 54, 42), (44, 92, 70), (196, 210, 218))),
    ("08_env_tree_giant_redwood", "redwood", ((116, 62, 40), (56, 96, 56), (82, 132, 72))),
    ("09_env_tree_cypress_spire", "cypress", ((74, 56, 38), (42, 84, 54), (64, 110, 68))),
    ("10_env_tree_coconut_palm", "palm", ((132, 96, 58), (58, 126, 62), (94, 162, 76))),
    ("11_env_tree_acacia_savanna", "acacia", ((108, 76, 48), (86, 122, 62), (118, 148, 76))),
    ("12_env_tree_swamp_mangrove", "mangrove", ((72, 58, 44), (62, 106, 66), (92, 136, 78))),
    ("13_env_tree_dead_gnarled", "dead", ((82, 68, 54), (104, 88, 70), (132, 114, 92))),
    ("14_env_tree_twisted_bonsai", "bonsai", ((96, 68, 46), (62, 116, 60), (92, 148, 76))),
    # 12 rocks & terrain
    ("15_env_rock_granite_boulder", "rock", ((108, 112, 118), (138, 142, 148), (168, 172, 178))),
    ("16_env_rock_mossy_boulder", "mossrock", ((104, 108, 110), (78, 128, 64), (138, 142, 144))),
    ("17_env_rock_snow_boulder", "snowrock", ((112, 120, 130), (192, 206, 216), (142, 152, 162))),
    ("18_env_rock_sandstone_mesa", "mesa", ((162, 108, 72), (194, 138, 92), (130, 82, 56))),
    ("19_env_rock_volcanic_basalt", "basalt", ((58, 58, 64), (86, 84, 90), (116, 112, 118))),
    ("20_env_rock_river_cobble_cluster", "cobbles", ((116, 120, 122), (148, 152, 154), (92, 98, 102))),
    ("21_env_rock_cliff_pillar", "pillar", ((122, 116, 104), (156, 148, 134), (90, 86, 78))),
    ("22_env_rock_natural_arch", "arch", ((124, 120, 112), (158, 152, 142), (92, 88, 82))),
    ("23_env_rock_basalt_columns", "columns", ((66, 70, 78), (94, 98, 108), (122, 126, 134))),
    ("24_env_rock_balancing_cairn", "cairn", ((120, 116, 110), (154, 150, 142), (92, 88, 84))),
    ("25_env_rock_crystal_vein", "crystal", ((76, 74, 86), (112, 182, 206), (168, 118, 206))),
    ("26_env_rock_standing_menhir", "menhir", ((112, 114, 112), (146, 148, 144), (82, 86, 84))),
    # 14 forest props & flora
    ("27_env_wood_hollow_stump", "stump", ((102, 72, 46), (144, 108, 70), (68, 118, 58))),
    ("28_env_wood_mossy_log", "log", ((104, 74, 48), (142, 106, 68), (74, 124, 60))),
    ("29_env_flora_giant_mushroom", "mushroom", ((208, 196, 174), (168, 62, 58), (218, 108, 92))),
    ("30_env_flora_fern_cluster", "fern", ((62, 52, 46), (56, 118, 58), (92, 158, 74))),
    ("31_env_flora_bamboo_cluster", "bamboo", ((98, 140, 68), (132, 172, 82), (72, 108, 52))),
    ("32_env_flora_thorn_bush", "bush", ((70, 56, 44), (64, 102, 54), (96, 136, 66))),
    ("33_env_prop_mossy_treant_statue", "treant", ((104, 100, 92), (76, 120, 66), (140, 136, 126))),
    ("34_env_prop_forest_shrine", "shrine", ((118, 108, 96), (146, 136, 120), (72, 116, 62))),
    ("35_env_prop_wooden_bridge", "bridge", ((112, 78, 50), (148, 108, 68), (82, 58, 38))),
    ("36_env_prop_stone_well", "well", ((112, 112, 114), (146, 146, 148), (112, 76, 48))),
    ("37_env_prop_wooden_fence", "fence", ((116, 82, 52), (152, 114, 74), (78, 56, 36))),
    ("38_env_prop_campfire_stone_ring", "campfire", ((112, 110, 108), (146, 142, 138), (214, 108, 42))),
    ("39_env_prop_lantern_post", "lantern", ((84, 62, 42), (218, 158, 62), (124, 92, 58))),
    ("40_env_prop_watchtower_ruin", "ruin", ((122, 116, 104), (154, 146, 132), (92, 86, 78))),
]


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def poly(d, pts, fill, outline=OUT, width=2 * SS):
    p = [(int(x), int(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=width, joint="curve")


def ell(d, box, fill, outline=OUT, width=2 * SS):
    d.ellipse(tuple(int(v) for v in box), fill=fill, outline=outline, width=width)


def blob(d, cx, cy, rx, ry, rng, fill, outline=OUT, n=14):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = rng.uniform(0.82, 1.12)
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    poly(d, pts, fill, outline, 2 * SS)


def bark_lines(d, x0, y0, x1, y1, rng, color, count=5):
    for i in range(count):
        t = (i + 0.6) / (count + 0.8)
        x = x0 + (x1 - x0) * t + rng.uniform(-3, 3) * SS
        y = y0 + (y1 - y0) * t
        d.line([(x - 4 * SS, y), (x + 4 * SS, y + rng.uniform(-3, 3) * SS)], fill=color, width=2 * SS)


def draw_tree(d, cx, base_y, top_y, kind, pal, rng, view, height, width):
    trunk, c1, c2 = pal
    th = height * (0.72 if kind in ("conifer", "snowconifer", "cypress") else 0.62)
    tw = width * (0.11 if kind not in ("redwood", "palm") else 0.085)
    lean = (0.04 if view in ("left", "front") else -0.04) * width
    if kind == "palm":
        lean = 0.16 * width if view in ("front", "back") else 0.06 * width
    if kind == "bonsai":
        lean = 0.22 * width if view in ("front", "left") else -0.08 * width
    tx = cx + lean
    trunk_pts = [
        (cx - tw, base_y), (cx + tw, base_y),
        (tx + tw * 0.55, base_y - th), (tx - tw * 0.55, base_y - th),
    ]
    poly(d, trunk_pts, trunk)
    # roots
    for s in (-1, 1):
        poly(d, [(cx + s * tw * 0.7, base_y - 14 * SS),
                 (cx + s * (tw + 18 * SS), base_y + 2 * SS),
                 (cx + s * tw * 0.2, base_y + 2 * SS)], shade(trunk, 0.85))
    if kind == "birch":
        bark_lines(d, cx, base_y, tx, base_y - th, rng, (58, 56, 52), 9)
    else:
        bark_lines(d, cx, base_y, tx, base_y - th, rng, shade(trunk, 0.7), 6)

    crown_y = base_y - th
    if kind in ("conifer", "snowconifer", "cypress"):
        tiers = 5 if kind != "cypress" else 6
        for i in range(tiers):
            t = i / tiers
            yy = crown_y + height * 0.10 - t * height * (0.58 if kind != "cypress" else 0.66)
            half = width * (0.44 if kind != "cypress" else 0.24) * (1 - t * 0.78)
            poly(d, [(tx, yy - height * 0.20), (tx - half, yy + height * 0.07),
                     (tx + half, yy + height * 0.07)], c1 if i % 2 == 0 else c2)
            if kind == "snowconifer":
                poly(d, [(tx, yy - height * 0.20), (tx - half * 0.35, yy - height * 0.065),
                         (tx + half * 0.35, yy - height * 0.065)], c2)
        return

    if kind == "palm":
        # curved fronds
        for i in range(7):
            a = -math.pi * (0.15 + 0.7 * i / 6) + (0.1 if view in ("left", "front") else -0.1)
            ln = width * rng.uniform(0.38, 0.52)
            px, py = tx, crown_y
            pts = [(px, py)]
            for k in range(1, 8):
                t = k / 7
                pts.append((px + math.cos(a) * ln * t, py + math.sin(a) * ln * t * 0.7 + 26 * SS * t * t))
            d.line([(int(x), int(y)) for x, y in pts], fill=c1, width=8 * SS)
            for k in range(2, 7):
                x, y = pts[k]
                side = -1 if math.cos(a) > 0 else 1
                d.line([(int(x), int(y)), (int(x + side * 12 * SS), int(y + 18 * SS))], fill=c2, width=3 * SS)
        return

    if kind in ("dead", "mangrove"):
        for s in (-1, 1):
            for j in range(3):
                by = crown_y + height * (0.14 + j * 0.10)
                ex = tx + s * width * (0.28 + j * 0.07)
                ey = by - height * (0.20 + j * 0.05)
                d.line([(int(tx), int(by)), (int(ex), int(ey))], fill=trunk, width=max(3, 9 - j * 2) * SS)
                d.line([(int(ex), int(ey)), (int(ex + s * 24 * SS), int(ey - 28 * SS))], fill=shade(trunk, 0.85), width=3 * SS)
        if kind == "mangrove":
            for s in (-1, 1):
                for j in range(3):
                    ax = cx + s * width * (0.10 + j * 0.06)
                    d.line([(int(cx), int(base_y - 46 * SS)), (int(ax), int(base_y + 4 * SS))], fill=shade(trunk, 0.8), width=4 * SS)
            blob(d, tx, crown_y - height * 0.12, width * 0.28, height * 0.13, rng, c1)
        return

    if kind == "willow":
        blob(d, tx, crown_y - height * 0.15, width * 0.36, height * 0.14, rng, c1)
        for i in range(13):
            fx = tx + (i - 6) * width * 0.055 + rng.uniform(-6, 6) * SS
            fy = crown_y - height * 0.13
            ln = height * rng.uniform(0.18, 0.34)
            d.line([(int(fx), int(fy)), (int(fx + rng.uniform(-8, 8) * SS), int(fy + ln))], fill=c2 if i % 2 else c1, width=5 * SS)
        return

    if kind == "acacia":
        for s in (-1, 1):
            d.line([(int(tx), int(crown_y + 12 * SS)), (int(tx + s * width * 0.24), int(crown_y - 22 * SS))], fill=trunk, width=7 * SS)
        blob(d, tx, crown_y - height * 0.18, width * 0.42, height * 0.085, rng, c1)
        blob(d, tx + width * 0.06, crown_y - height * 0.23, width * 0.28, height * 0.07, rng, c2)
        return

    if kind == "bonsai":
        for ox, oy, rx, ry in [(-0.20, 0.26, 0.24, 0.06), (0.20, 0.34, 0.20, 0.055), (0.02, 0.43, 0.26, 0.065)]:
            blob(d, tx + ox * width, crown_y - oy * height, rx * width, ry * height, rng, c2 if ox > 0 else c1)
        return

    # Broadleaf (oak, birch, maple, blossom, redwood, mangrove)
    n = 9 if kind in ("oak", "redwood", "maple", "blossom") else 7
    cy = crown_y - height * 0.20
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
        rad = width * rng.uniform(0.16, 0.28)
        bx = tx + math.cos(a) * rad
        by = cy + math.sin(a) * height * 0.12
        rx, ry = width * rng.uniform(0.16, 0.24), height * rng.uniform(0.085, 0.13)
        blob(d, bx, by, rx, ry, rng, c1 if i % 2 == 0 else c2)
    blob(d, tx, cy - height * 0.07, width * 0.22, height * 0.11, rng, c2)


def draw_rock(d, cx, base_y, top_y, kind, pal, rng, view, height, width):
    base, mid, hi = pal
    hw = width * 0.38
    top = base_y - height * 0.84
    pts = [(cx - hw, base_y), (cx - hw * 1.05, base_y - height * 0.38),
           (cx - hw * 0.62, top + height * 0.16), (cx - hw * 0.08, top),
           (cx + hw * 0.58, top + height * 0.12), (cx + hw * 1.02, base_y - height * 0.42),
           (cx + hw * 0.94, base_y)]
    if kind == "mesa":
        pts = [(cx - hw, base_y), (cx - hw * 0.92, base_y - height * 0.58),
               (cx - hw * 0.72, top), (cx + hw * 0.72, top),
               (cx + hw * 0.92, base_y - height * 0.58), (cx + hw, base_y)]
    elif kind == "pillar" or kind == "menhir":
        pts = [(cx - hw * 0.55, base_y), (cx - hw * 0.48, top + height * 0.12),
               (cx - hw * 0.18, top), (cx + hw * 0.28, top + height * 0.04),
               (cx + hw * 0.52, base_y - height * 0.30), (cx + hw * 0.55, base_y)]
    elif kind == "cairn":
        poly(d, [(cx - hw * 0.65, base_y), (cx - hw * 0.72, base_y - height * 0.22),
                 (cx + hw * 0.72, base_y - height * 0.22), (cx + hw * 0.65, base_y)], base)
        poly(d, [(cx - hw * 0.52, base_y - height * 0.22), (cx - hw * 0.58, base_y - height * 0.46),
                 (cx + hw * 0.58, base_y - height * 0.46), (cx + hw * 0.52, base_y - height * 0.22)], mid)
        poly(d, [(cx - hw * 0.36, base_y - height * 0.46), (cx - hw * 0.30, base_y - height * 0.68),
                 (cx + hw * 0.30, base_y - height * 0.68), (cx + hw * 0.36, base_y - height * 0.46)], base)
        ell(d, (cx - hw * 0.22, base_y - height * 0.90, cx + hw * 0.22, base_y - height * 0.68), hi)
        return
    elif kind == "arch":
        # two legs + lintel with arch opening
        poly(d, [(cx - hw, base_y), (cx - hw * 0.95, top + height * 0.18),
                 (cx + hw * 0.95, top + height * 0.18), (cx + hw, base_y),
                 (cx + hw * 0.52, base_y), (cx + hw * 0.48, base_y - height * 0.42),
                 (cx + hw * 0.16, base_y - height * 0.50), (cx - hw * 0.16, base_y - height * 0.50),
                 (cx - hw * 0.48, base_y - height * 0.42), (cx - hw * 0.52, base_y)], mid)
        return
    elif kind == "columns":
        for i in range(5):
            xx = cx + (i - 2) * hw * 0.40
            hh = height * (0.84 - abs(i - 2) * 0.10)
            poly(d, [(xx - hw * 0.16, base_y), (xx - hw * 0.16, base_y - hh),
                     (xx + hw * 0.16, base_y - hh), (xx + hw * 0.16, base_y)],
                 [base, mid, hi, mid, base][i])
        return
    elif kind == "cobbles":
        for i, (ox, oy, rx, ry) in enumerate([(-0.42, 0, 0.24, 0.16), (0.0, 0.02, 0.28, 0.19),
                                               (0.44, 0, 0.23, 0.15), (-0.16, -0.22, 0.21, 0.15),
                                               (0.24, -0.25, 0.20, 0.14)]):
            ell(d, (cx + (ox - rx) * width * 0.62, base_y - (oy + ry) * height * 0.72,
                    cx + (ox + rx) * width * 0.62, base_y - (oy - ry) * height * 0.72), [base, mid, hi][i % 3])
        return
    poly(d, pts, base)
    # facets
    poly(d, [(cx - hw * 0.62, top + height * 0.16), (cx - hw * 0.08, top),
             (cx + hw * 0.10, base_y - height * 0.36), (cx - hw * 0.28, base_y - height * 0.32)], mid, None)
    poly(d, [(cx - hw * 0.08, top), (cx + hw * 0.58, top + height * 0.12),
             (cx + hw * 0.48, base_y - height * 0.38), (cx + hw * 0.10, base_y - height * 0.36)], hi, None)
    if kind in ("mossrock", "snowrock"):
        cap = (78, 128, 64) if kind == "mossrock" else (196, 210, 218)
        poly(d, [(cx - hw * 0.60, top + height * 0.18), (cx - hw * 0.08, top),
                 (cx + hw * 0.54, top + height * 0.14), (cx + hw * 0.30, top + height * 0.30),
                 (cx - hw * 0.20, top + height * 0.34)], cap)
    if kind == "crystal":
        for ox, hh, col in [(-0.42, 0.34, mid), (0.0, 0.52, hi), (0.38, 0.40, mid)]:
            xx = cx + ox * width
            poly(d, [(xx - 14 * SS, top + height * 0.32), (xx, top + height * (0.32 - hh)),
                     (xx + 14 * SS, top + height * 0.32)], col)
    if kind == "menhir":
        d.line([(int(cx - 12 * SS), int(top + height * 0.20)),
                (int(cx + 6 * SS), int(top + height * 0.48))], fill=shade(base, 0.65), width=3 * SS)


def draw_prop(d, cx, base_y, top_y, kind, pal, rng, view, height, width):
    a, b, c = pal
    hw = width * 0.36
    if kind == "stump":
        poly(d, [(cx - hw * 0.7, base_y), (cx - hw * 0.6, base_y - height * 0.52),
                 (cx + hw * 0.6, base_y - height * 0.52), (cx + hw * 0.7, base_y)], a)
        ell(d, (cx - hw * 0.6, base_y - height * 0.60, cx + hw * 0.6, base_y - height * 0.44), b)
        ell(d, (cx - hw * 0.32, base_y - height * 0.56, cx + hw * 0.32, base_y - height * 0.48), (62, 44, 30))
        blob(d, cx - hw * 0.52, base_y - height * 0.10, width * 0.12, height * 0.06, rng, c)
    elif kind == "log":
        ell(d, (cx - hw, base_y - height * 0.38, cx + hw, base_y - height * 0.04), a)
        ell(d, (cx - hw * 0.82, base_y - height * 0.34, cx - hw * 0.58, base_y - height * 0.08), b)
        blob(d, cx + hw * 0.25, base_y - height * 0.34, width * 0.16, height * 0.06, rng, c)
    elif kind == "mushroom":
        poly(d, [(cx - hw * 0.18, base_y), (cx - hw * 0.14, base_y - height * 0.50),
                 (cx + hw * 0.14, base_y - height * 0.50), (cx + hw * 0.18, base_y)], a)
        ell(d, (cx - hw, base_y - height * 0.86, cx + hw, base_y - height * 0.42), b)
        for ox in (-0.45, 0.05, 0.42):
            ell(d, (cx + ox * width - 12 * SS, base_y - height * 0.74,
                    cx + ox * width + 12 * SS, base_y - height * 0.66), c)
    elif kind in ("fern", "bush", "bamboo"):
        n = 6 if kind == "bamboo" else 9
        for i in range(n):
            ox = (i - (n - 1) / 2) * (width * 0.11)
            h = height * rng.uniform(0.55, 0.85)
            if kind == "bamboo":
                poly(d, [(cx + ox - 6 * SS, base_y), (cx + ox - 5 * SS, base_y - h),
                         (cx + ox + 5 * SS, base_y - h), (cx + ox + 6 * SS, base_y)], [a, b, c][i % 3])
                for k in range(3):
                    yy = base_y - h * (0.35 + k * 0.2)
                    d.line([(int(cx + ox - 8 * SS), int(yy)), (int(cx + ox + 8 * SS), int(yy))], fill=OUT, width=2 * SS)
            else:
                d.line([(int(cx), int(base_y)), (int(cx + ox), int(base_y - h))], fill=a, width=3 * SS)
                blob(d, cx + ox, base_y - h, width * 0.10, height * 0.06, rng, b if i % 2 else c)
    elif kind == "treant":
        poly(d, [(cx - hw * 0.55, base_y), (cx - hw * 0.42, base_y - height * 0.72),
                 (cx + hw * 0.42, base_y - height * 0.72), (cx + hw * 0.55, base_y)], a)
        for s in (-1, 1):
            d.line([(int(cx + s * hw * 0.4), int(base_y - height * 0.62)),
                    (int(cx + s * hw * 1.05), int(base_y - height * 0.40))], fill=a, width=10 * SS)
        ell(d, (cx - hw * 0.36, base_y - height * 0.88, cx + hw * 0.36, base_y - height * 0.64), c)
        blob(d, cx + hw * 0.25, base_y - height * 0.12, width * 0.14, height * 0.07, rng, b)
    elif kind in ("shrine", "ruin", "watchtower_ruin"):
        poly(d, [(cx - hw * 0.8, base_y), (cx - hw * 0.72, base_y - height * 0.14),
                 (cx + hw * 0.72, base_y - height * 0.14), (cx + hw * 0.8, base_y)], a)
        for s in (-1, 1):
            poly(d, [(cx + s * hw * 0.55 - 12 * SS, base_y - height * 0.14),
                     (cx + s * hw * 0.55 - 10 * SS, base_y - height * 0.70),
                     (cx + s * hw * 0.55 + 10 * SS, base_y - height * 0.70),
                     (cx + s * hw * 0.55 + 12 * SS, base_y - height * 0.14)], c)
        poly(d, [(cx - hw * 0.85, base_y - height * 0.70), (cx, base_y - height * 0.92),
                 (cx + hw * 0.85, base_y - height * 0.70)], b)
    elif kind == "bridge":
        poly(d, [(cx - hw, base_y - height * 0.26), (cx + hw, base_y - height * 0.26),
                 (cx + hw, base_y - height * 0.16), (cx - hw, base_y - height * 0.16)], b)
        for i in range(6):
            xx = cx - hw + (2 * hw) * (i + 0.5) / 6
            poly(d, [(xx - 8 * SS, base_y), (xx - 8 * SS, base_y - height * 0.60),
                     (xx + 8 * SS, base_y - height * 0.60), (xx + 8 * SS, base_y)], a)
            d.line([(int(xx), int(base_y - height * 0.24)), (int(xx), int(base_y - height * 0.56))], fill=c, width=3 * SS)
    elif kind == "well":
        poly(d, [(cx - hw * 0.72, base_y), (cx - hw * 0.68, base_y - height * 0.32),
                 (cx + hw * 0.68, base_y - height * 0.32), (cx + hw * 0.72, base_y)], a)
        for s in (-1, 1):
            poly(d, [(cx + s * hw * 0.56 - 8 * SS, base_y - height * 0.32),
                     (cx + s * hw * 0.56 - 8 * SS, base_y - height * 0.72),
                     (cx + s * hw * 0.56 + 8 * SS, base_y - height * 0.72),
                     (cx + s * hw * 0.56 + 8 * SS, base_y - height * 0.32)], c)
        poly(d, [(cx - hw * 0.85, base_y - height * 0.72), (cx, base_y - height * 0.88),
                 (cx + hw * 0.85, base_y - height * 0.72)], b)
    elif kind == "fence":
        for i in range(4):
            xx = cx - hw + (2 * hw) * i / 3
            poly(d, [(xx - 9 * SS, base_y), (xx - 9 * SS, base_y - height * 0.62),
                     (xx, base_y - height * 0.72), (xx + 9 * SS, base_y - height * 0.62),
                     (xx + 9 * SS, base_y)], a)
        for f in (0.28, 0.50):
            poly(d, [(cx - hw - 6 * SS, base_y - height * f),
                     (cx + hw + 6 * SS, base_y - height * (f + 0.05)),
                     (cx + hw + 6 * SS, base_y - height * (f - 0.02)),
                     (cx - hw - 6 * SS, base_y - height * (f - 0.07))], b)
    elif kind == "campfire":
        for ox in (-0.55, -0.18, 0.22, 0.58):
            ell(d, (cx + (ox - 0.16) * width, base_y - height * 0.14,
                    cx + (ox + 0.16) * width, base_y + height * 0.02), a)
        poly(d, [(cx - 26 * SS, base_y - height * 0.04), (cx + 8 * SS, base_y - height * 0.38),
                 (cx + 26 * SS, base_y - height * 0.04)], c)
        poly(d, [(cx - 14 * SS, base_y - height * 0.04), (cx + 2 * SS, base_y - height * 0.28),
                 (cx + 16 * SS, base_y - height * 0.04)], (236, 174, 62))
    elif kind == "lantern":
        poly(d, [(cx - 10 * SS, base_y), (cx - 8 * SS, base_y - height * 0.78),
                 (cx + 8 * SS, base_y - height * 0.78), (cx + 10 * SS, base_y)], a)
        d.line([(int(cx), int(base_y - height * 0.78)), (int(cx + hw * 0.55), int(base_y - height * 0.78))], fill=a, width=6 * SS)
        lx = cx + hw * 0.55
        poly(d, [(lx - 20 * SS, base_y - height * 0.78), (lx + 20 * SS, base_y - height * 0.78),
                 (lx + 16 * SS, base_y - height * 0.54), (lx - 16 * SS, base_y - height * 0.54)], b)
        poly(d, [(lx - 24 * SS, base_y - height * 0.78), (lx, base_y - height * 0.88),
                 (lx + 24 * SS, base_y - height * 0.78)], c)


def draw_topdown(d, cx, cy, kind, pal, rng, radius):
    a, b, c = pal
    if kind in TREE_KINDS or kind in ("treant",) or kind in FLORA_KINDS:
        for i in range(9):
            ang = 2 * math.pi * i / 9 + rng.uniform(-0.15, 0.15)
            r = radius * rng.uniform(0.45, 0.80)
            blob(d, cx + math.cos(ang) * r, cy + math.sin(ang) * r,
                 radius * 0.34, radius * 0.30, rng, b if i % 2 else c)
        ell(d, (cx - radius * 0.16, cy - radius * 0.16, cx + radius * 0.16, cy + radius * 0.16), a)
    elif kind in ROCK_KINDS:
        blob(d, cx, cy, radius * 0.78, radius * 0.62, rng, a)
        blob(d, cx - radius * 0.15, cy - radius * 0.12, radius * 0.38, radius * 0.30, rng, b)
    else:
        ell(d, (cx - radius * 0.7, cy - radius * 0.45, cx + radius * 0.7, cy + radius * 0.45), a)
        ell(d, (cx - radius * 0.45, cy - radius * 0.28, cx + radius * 0.45, cy + radius * 0.28), b)


def draw_three_quarter(d, cx, base_y, kind, pal, rng, height, width):
    # Slight perspective: draw a wider front face + a shifted narrower side face
    a, b, c = pal
    if kind in TREE_KINDS or kind in ("treant",) or kind in FLORA_KINDS:
        draw_tree(d, cx - width * 0.06, base_y, base_y - height, kind, pal, rng, "3/4", height, width * 0.92)
    elif kind in ROCK_KINDS:
        draw_rock(d, cx, base_y, base_y - height, kind, pal, rng, "3/4", height, width * 0.95)
    else:
        draw_prop(d, cx, base_y, base_y - height, kind, pal, rng, "3/4", height, width)


def caption(d, text, x, y, font):
    d.text((int(x), int(y)), text, fill=(58, 62, 68), font=font)


def make_sheet(name, kind, pal, seed, out_path):
    rng = random.Random(seed)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13 * SS)
        font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11 * SS)
    except OSError:
        font = ImageFont.load_default()
        font_sm = font

    top_labels = ["FRONT VIEW", "LEFT PROFILE", "RIGHT PROFILE", "BACK VIEW"]
    bot_labels = ["TOP VIEW", "BOTTOM VIEW", "3/4 PERSPECTIVE", "DETAIL CALLOUTS"]
    views = ["front", "left", "right", "back"]
    subject_base = int(TOP_H * 0.81)   # ~365*SS, well above caption band
    subject_top = int(TOP_H * 0.10)    # ~45*SS
    height = subject_base - subject_top
    width = CELL_W * 0.78

    for i, (vname, label) in enumerate(zip(views, top_labels)):
        x0 = i * CELL_W
        cx = x0 + CELL_W * 0.5
        # small offset variation per angle while keeping identical height
        shift = {"front": 0.0, "left": -0.035, "right": 0.035, "back": 0.01}[vname] * CELL_W
        cx += shift
        view_rng = random.Random(seed + i * 17)
        if kind in TREE_KINDS or kind in ("treant",) or kind in FLORA_KINDS:
            if kind in ("stump", "log", "mushroom"):
                draw_prop(d, cx, subject_base, subject_top, kind, pal, view_rng, vname, height * 0.55, width * 0.75)
            else:
                draw_tree(d, cx, subject_base, subject_top, kind, pal, view_rng, vname, height, width)
        elif kind in ROCK_KINDS:
            draw_rock(d, cx, subject_base, subject_top, kind, pal, view_rng, vname, height * 0.86, width)
        else:
            draw_prop(d, cx, subject_base, subject_top, kind, pal, view_rng, vname, height * 0.86, width)
        # caption in band right above y_split, with blank gap above it
        caption(d, label, x0 + CELL_W * 0.28, TOP_H - 42 * SS, font)

    # Bottom row: TOP, BOTTOM, 3/4, DETAIL CALLOUTS
    by0 = TOP_H
    bcy = by0 + BOT_H * 0.42
    radius = CELL_W * 0.26
    draw_topdown(d, CELL_W * 0.5, bcy, kind, pal, random.Random(seed + 101), radius)
    draw_topdown(d, CELL_W * 1.5, bcy, kind, pal, random.Random(seed + 202), radius * 0.88)
    draw_three_quarter(d, CELL_W * 2.5, by0 + BOT_H * 0.78, kind, pal, random.Random(seed + 303),
                       BOT_H * 0.62, CELL_W * 0.68)
    # detail callouts: two circles with zoomed texture/part snippets
    dcx, dcy = CELL_W * 3.5, bcy
    ell(d, (dcx - 120 * SS, dcy - 110 * SS, dcx - 10 * SS, dcy + 10 * SS), pal[0])
    ell(d, (dcx + 10 * SS, dcy - 30 * SS, dcx + 125 * SS, dcy + 85 * SS), pal[1])
    for k in range(5):
        xx = dcx - 100 * SS + k * 18 * SS
        d.line([(xx, dcy - 80 * SS), (xx + 12 * SS, dcy - 20 * SS)], fill=shade(pal[0], 0.65), width=2 * SS)
    for k in range(4):
        ell(d, (dcx + 28 * SS + k * 22 * SS, dcy + 4 * SS + (k % 2) * 18 * SS,
                dcx + 42 * SS + k * 22 * SS, dcy + 18 * SS + (k % 2) * 18 * SS), pal[2])

    for i, label in enumerate(bot_labels):
        caption(d, label, i * CELL_W + CELL_W * 0.27, H - 42 * SS, font_sm)

    img = img.resize((1600, 900), Image.Resampling.LANCZOS)
    img.save(out_path, "PNG", optimize=True)


def main():
    out_dir = Path(__file__).resolve().parent / "forest_env"
    out_dir.mkdir(parents=True, exist_ok=True)
    for idx, (name, kind, pal) in enumerate(ASSETS):
        make_sheet(name, kind, pal, 1042 + idx * 31, out_dir / f"{name}_4x2.png")
    print(f"Generated {len(ASSETS)} 4x2 turnaround sheets in {out_dir}")


if __name__ == "__main__":
    main()
