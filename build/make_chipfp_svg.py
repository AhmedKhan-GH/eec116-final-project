"""Chip floorplan mockup as SVG.  1 unit = 1 lambda, y up in layout, flipped for SVG."""
import re
from chip_plan import BOTTOM, TOP, LEFT, RIGHT, D as PD, PITCH
S = 16210; DEPTH = 1768; M = 700
COL = {'pad_in': '#aae196', 'pad_out': '#96c3f0', 'pad_out_side': '#96c3f0', 'pad_vddio': '#f0aac8', 'pad_gndio': '#cdcdf0',
       'pad_vddcore': '#ffcd96', 'pad_vddcore_grid': '#ffcd96', 'pad_gndcore': '#f0dc78', 'pad_gap': '#e6e6e6'}
LAB = {'pad_in': 'In', 'pad_out': 'Out', 'pad_out_side': 'Out', 'pad_vddio': 'VddIo', 'pad_gndio': 'GndIo',
       'pad_vddcore': 'VddCore', 'pad_vddcore_grid': 'VddCore', 'pad_gndcore': 'GndCore', 'pad_gap': ''}
RING = [('VddIo', 1768, '#e04080'), ('GndIo', 2213, '#6060c0'), ('VddCore', 2658, '#e08020'), ('GndCore', 3103, '#b09000')]
o = []; X = lambda x: M + x; Y = lambda y: M + S - y
def rect(x1, y1, x2, y2, fill, sw=12, extra=''):
    x1, x2 = sorted((x1, x2)); y1, y2 = sorted((y1, y2))
    o.append(f'<rect x="{X(x1)}" y="{Y(y2)}" width="{x2-x1}" height="{y2-y1}" fill="{fill}" stroke="black" stroke-width="{sw}"{extra}/>')
def text(x, y, s, fs=230, rot=False, bold=True):
    tr = f' transform="rotate(-90 {X(x)} {Y(y)})"' if rot else ''
    o.append(f'<text x="{X(x)}" y="{Y(y)}" font-size="{fs}" font-family="DejaVu Sans"{" font-weight=\"bold\"" if bold else ""} '
             f'text-anchor="middle" dominant-baseline="central"{tr}>{s}</text>')
uses = re.findall(r'use (\S+)\s+\S+\ntimestamp \d+\ntransform (.+)\nbox (.+)', open('chip.mag').read())
for name, t, b in uses:
    a, bb, c, d, e, f = map(int, t.split()); x1, y1, x2, y2 = map(int, b.split())
    pts = [(a * x + bb * y + c, d * x + e * y + f) for x, y in ((x1, y1), (x2, y2))]
    (px1, py1), (px2, py2) = pts; px1, px2 = sorted((px1, px2)); py1, py2 = sorted((py1, py2))
    if name == 'core':
        rect(px1, py1, px2, py2, '#ffffff', 14); text((px1 + px2) / 2, (py1 + py2) / 2, 'Core', 220); continue
    if name == 'pad_corner': continue
    # keep only the outer part (bond pad + driver); the ring zone is drawn separately
    if py1 == 0: py2 = DEPTH
    elif py2 == S: py1 = S - DEPTH
    elif px1 == 0: px2 = DEPTH
    else: px1 = S - DEPTH
    rect(px1, py1, px2, py2, COL[name])
    vert = py1 == 0 or py2 == S
    i = ((px1 if vert else py1) - PD) // PITCH
    sig = (BOTTOM if py1 == 0 else TOP if py2 == S else LEFT if px1 == 0 else RIGHT)[i]
    if sig != 'gap': text((px1 + px2) / 2, (py1 + py2) / 2, sig, 210 if len(sig) > 5 else 240, rot=vert)
C = 3437
for x in (0, S - C):
    for y in (0, S - C): rect(x, y, x + C, y + C, '#ffffff', 0)
for n, r, col in RING:
    w = 334; o.append(f'<rect x="{X(r + w/2)}" y="{Y(S - r - w/2)}" width="{S - 2*r - w}" height="{S - 2*r - w}" fill="none" '
                      f'stroke="{col}" stroke-width="{w}" opacity="0.85"/>')
    text(S / 2, r + w / 2, n, 200)
o.append(f'<rect x="{X(0)}" y="{Y(S)}" width="{S}" height="{S}" fill="none" stroke="black" stroke-width="16"/>')
o.append(f'<line x1="{X(0)}" y1="{Y(0)+320}" x2="{X(S)}" y2="{Y(0)+320}" stroke="black" stroke-width="14"/>')
text(S / 2, -560, f'{S}λ', 300, bold=False)
o.append(f'<line x1="{X(S)+320}" y1="{Y(S)}" x2="{X(S)+320}" y2="{Y(0)}" stroke="black" stroke-width="14"/>')
o.append(f'<text x="{X(S)+420}" y="{Y(S/2)}" font-size="300" font-family="DejaVu Sans" dominant-baseline="central" '
         f'transform="rotate(-90 {X(S)+500} {Y(S/2)})" text-anchor="middle">{S}λ</text>')
W = S + 2 * M + 300
svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{W/10:.0f}" height="{W/10:.0f}" '
       f'viewBox="0 0 {W} {W}">\n<rect width="100%" height="100%" fill="white"/>\n' + '\n'.join(o) + '\n</svg>\n')
open('../report/fig/chip_floorplan.svg', 'w').write(svg)
