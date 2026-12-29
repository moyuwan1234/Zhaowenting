#!/usr/bin/env python3
"""Rebuild editable geometry and sample count graphics; no image generation.

Run from anywhere: python 04-设计规范与分项数字资产/数据轨资产/build_calibration.py
Input: 02-数据集与逻辑定稿/展示样本集-V1.0.csv.
Output: sibling SVG and 02-数据集与逻辑定稿/环形几何参数-V1.1.csv.
"""
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape
import csv
import math

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "02-数据集与逻辑定稿" / "展示样本集-V1.0.csv"
DEST = Path(__file__).resolve().parent
with SOURCE.open(encoding="utf-8-sig", newline="") as source:
    rows = sorted(csv.DictReader(source), key=lambda x: int(x["轮盘顺序"]))
assert len(rows) == 10 and len({r["原始编号"] for r in rows}) == 10
assert [int(r["轮盘顺序"]) for r in rows] == list(range(1, 11))

IDENTITIES = [
    ("童子", "#204F86", "#DCE5EF", 3),
    ("坐骑", "#B67B16", "#F4E5C7", 3),
    ("其他所属", "#356B50", "#DBE7DB", 2),
    ("拟制亲缘", "#B84F29", "#F4D9C9", 1),
    ("原所属未明", "#626D59", "#E4E6DB", 1),
]
CAUSES = [
    ("安排试炼", 2, "金角、银角"), ("自行离开", 2, "黄眉、玉兔"),
    ("外界契机", 2, "灵感、赛太岁"), ("待核／未明", 4, "青牛、白鹿、大鹏、黑熊"),
]
FATES = [
    ("归还所属", 8, "#204F86"), ("收服任职", 1, "#B67B16"), ("被如来收服", 1, "#B84F29")
]
assert Counter(r["展示身份组"] for r in rows) == {a: n for a, _, _, n in IDENTITIES}
assert Counter(r["展示动因组"] for r in rows) == {a: n for a, n, _ in CAUSES}
assert Counter(r["展示归宿组"] for r in rows) == {a: n for a, n, _ in FATES}
assert [r["展示身份组"] for r in rows] == [a for a, _, _, n in IDENTITIES for _ in range(n)]
assert sum(n for _, _, _, n in IDENTITIES) * 36 == 360
palette = {a: (dark, light) for a, dark, light, _ in IDENTITIES}

CX, CY = 352, 380
OUT, SPLIT, IN = 330, 230, 137
START = -144
STEP = 360 / len(rows)
BG, INK = "#FAF6EB", "#242B2E"

def point(radius, angle):
    t = math.radians(angle)
    return CX + radius * math.cos(t), CY + radius * math.sin(t)

def fmt(p):
    return f"{p[0]:.6f},{p[1]:.6f}"

def annular(r_outer, r_inner, a0, a1):
    span = a1 - a0
    assert 0 < span < 360
    large = int(span > 180)
    return (
        f"M {fmt(point(r_outer, a0))} A {r_outer},{r_outer} 0 {large} 1 {fmt(point(r_outer, a1))} "
        f"L {fmt(point(r_inner, a1))} A {r_inner},{r_inner} 0 {large} 0 {fmt(point(r_inner, a0))} Z"
    )

def label(x, y, s, size=19, color=INK, weight=500, anchor="start"):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{escape(str(s))}</text>')

def rect(x, y, w, h, fill, stroke="none", sw=1, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'

def line(x1, y1, x2, y2, stroke="#B7B1A5", width=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{width}"/>'

parts = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<svg xmlns="http://www.w3.org/2000/svg" width="1086" height="760" viewBox="0 0 1086 760" role="img" aria-labelledby="title desc">',
    '<title id="title">西游妖怪身份档案 V1.1 精确数据图层</title>',
    '<desc id="desc">10个独立等角36度角色单元；5类身份占3、3、2、1、1；动因2、2、2、4；归宿8、1、1。只用于选录样本，不是全书统计。此图层不含原稿插画。</desc>',
    '<g font-family="Noto Sans CJK SC, Microsoft YaHei, PingFang SC, sans-serif">',
    f'<g id="paper"><rect width="1086" height="760" fill="{BG}"/></g>',
    '<defs>',
]
for i, r in enumerate(rows):
    a0 = START + i * STEP
    a1 = a0 + STEP
    parts.append(f'<clipPath id="portrait-mask-{r["原始编号"]}"><path d="{annular(OUT, SPLIT, a0, a1)}"/></clipPath>')
parts += ['</defs>', '<g id="ring-outer">']
angles = []
for i, r in enumerate(rows):
    a0 = START + i * STEP
    a1 = a0 + STEP
    mid = (a0 + a1) / 2
    dark, light = palette[r["展示身份组"]]
    rid = r["原始编号"]
    parts.append(f'<g id="character-{rid}" data-start-angle="{a0:g}" data-end-angle="{a1:g}" data-span="{STEP:g}">')
    parts.append(f'<title>{escape(r["图面名称"] + "，" + r["展示身份组"] + "，第" + r["证据回目"] + "回")}</title>')
    parts.append(f'<path id="wedge-{rid}" d="{annular(OUT, SPLIT, a0, a1)}" fill="{light}" stroke="{BG}" stroke-width="2"/>')
    px, py = point(282, mid)
    # Label layers are independent of the sector and optional future portrait artwork.
    parts.append(label(px, py - 3, r["图面名称"], 21, INK, 700, "middle"))
    parts.append(label(px, py + 22, "第" + r["证据回目"] + "回", 15, dark, 600, "middle"))
    parts.append('</g>')
    angles.append([rid, r["图面名称"], r["展示身份组"], f"{a0:g}", f"{a1:g}", f"{STEP:g}", f"{mid:g}"])
parts += ['</g>', '<g id="ring-categories">']
offset = 0
for a, dark, light, n in IDENTITIES:
    a0, a1 = START + offset * STEP, START + (offset + n) * STEP
    parts.append(f'<g data-category="{a}" data-count="{n}" data-span="{n*STEP:g}">')
    parts.append(f'<path d="{annular(SPLIT, IN, a0, a1)}" fill="{dark}" stroke="{BG}" stroke-width="2"/>')
    px, py = point(183, (a0 + a1) / 2)
    if a == "原所属未明":
        parts += [label(px, py - 10, "原所属", 16, "#FFFFFF", 600, "middle"),
                  label(px, py + 10, "未明 1", 16, "#FFFFFF", 600, "middle")]
    else:
        parts += [label(px, py - 5, a, 20 if n > 1 else 16, "#FFFFFF", 700, "middle"),
                  label(px, py + 25, n, 26, "#FFFFFF", 700, "middle")]
    parts.append('</g>')
    offset += n
parts += ['</g>', '<g id="ring-center">',
          f'<circle cx="{CX}" cy="{CY}" r="{IN-2}" fill="{BG}" stroke="#C9C4B8" stroke-width="1"/>',
          label(CX, CY-24, "西游妖怪", 30, INK, 700, "middle"),
          label(CX, CY+15, "身份图谱", 30, INK, 700, "middle"),
          label(CX, CY+50, "10 个代表角色", 18, "#204F86", 600, "middle"),
          '</g>']

# All count squares use identical dimensions; a square is one role, not a percentage.
X, RIGHT = 728, 1066
parts += ['<g id="cause-chart">', label(X, 78, "下界动因／情境", 28, INK, 700), line(X, 91, RIGHT, 91, INK, 2)]
for i, (name, count, names) in enumerate(CAUSES):
    y = 111 + i * 62
    parts.append(label(X, y+18, name, 20, INK, 700))
    parts.append(label(RIGHT-2, y+18, count, 24, "#204F86", 700, "end"))
    parts.append(label(X, y+43, names, 15, INK, 400))
    for j in range(count):
        parts.append(rect(938+j*25, y+27, 20, 20, "#D3D4CE" if i==3 else "#204F86",
                          "#777C75" if i==3 else "none", extra=f'data-cause="{name}" data-unit="1"'))
    if i<3:
        parts.append(line(X, y+55, RIGHT, y+55))
parts += [label(X, 375, "外界契机仅表示离开时的情境。", 15, "#555B55"), '</g>']

parts += ['<g id="fate-chart">', label(X, 431, "最终归宿", 28, INK, 700), line(X, 444, RIGHT, 444, INK, 2)]
for i, (name, count, color) in enumerate(FATES):
    y = 468+i*44
    parts.extend([rect(X, y-15, 17, 17, color), label(X+28, y, name, 20, INK, 600),
                  label(RIGHT-2, y, count, 24, color, 700, "end")])
index = 0
for name, count, color in FATES:
    for j in range(count):
        parts.append(rect(X+index*33, 596, 29, 29, color, extra=f'data-fate="{name}" data-unit="1"'))
        index += 1
assert index == 10
parts += [label(X, 651, "1 格 = 1 个角色", 17, INK, 500), '</g>',
          '<g id="scope-note">',
          line(22, 724, 1066, 724, INK, 1),
          label(22, 744, "外圈每单元 36° · 选录 10 个角色（非全书统计） · 证据回目见展示样本表", 15, INK),
          '</g>', '</g>', '</svg>']

DEST.mkdir(exist_ok=True)
svg_path = DEST / "西游妖怪身份档案-V1.1-精确数据图层.svg"
svg_path.write_text("\n".join(parts)+"\n", encoding="utf-8")
with (ROOT/"02-数据集与逻辑定稿"/"环形几何参数-V1.1.csv").open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["原始编号","图面名称","展示身份组","起始角度°","结束角度°","扇区角度°","中心角度°"])
    writer.writerows(angles)
print("Verified: 10 distinct roles * 36° = 360°; category spans 108/108/72/36/36°; counts", [n for _,n,_ in CAUSES], [n for _,n,_ in FATES])
print(svg_path)
