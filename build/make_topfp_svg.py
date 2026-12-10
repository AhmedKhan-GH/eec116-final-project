"""Top-level floorplan mockup as SVG from top.mag.  1 unit = 1 lambda."""
import re
from chip_plan import BOTTOM, TOP, LEFT, RIGHT, D as PD, PITCH, OUTS, INS
S = 16210
t = open('top.mag').read()
m6 = [tuple(map(int, l.split()[1:5])) for l in t.split('<< metal6 >>')[1].split('<<')[0].strip().splitlines() if l.startswith('rect')]
labs = [(int(a), int(b), n) for a, b, n in re.findall(r'rlabel metal6 (-?\d+) (-?\d+) \S+ \S+ \d+ (\S+)', t)]
nf = []
for tr in re.findall(r'use ninepF\s+\S+\ntimestamp \d+\ntransform (.+)', t):
    a, b, c, d, e, f = map(int, tr.split())
    pts = [(a * x + b * y + c, d * x + e * y + f) for x, y in ((-52, 60), (3722, 857))]
    nf.append((min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)))
xs = [r[0] for r in m6 + nf] + [r[2] for r in m6 + nf] + [0, S]; ys = [r[1] for r in m6 + nf] + [r[3] for r in m6 + nf] + [0, S]
X0, X1, Y0, Y1 = min(xs) - 1800, max(xs) + 400, min(ys) - 400, max(ys) + 400
o = []; X = lambda x: x - X0; Y = lambda y: Y1 - y
def rect(x1, y1, x2, y2, fill, sw=14):
    o.append(f'<rect x="{X(x1)}" y="{Y(y2)}" width="{x2-x1}" height="{y2-y1}" fill="{fill}" stroke="black" stroke-width="{sw}"/>')
def text(x, y, s, fs=240, rot=False, bold=True):
    tr = f' transform="rotate(-90 {X(x)} {Y(y)})"' if rot else ''
    o.append(f'<text x="{X(x)}" y="{Y(y)}" font-size="{fs}" font-family="DejaVu Sans"{" font-weight=\"bold\"" if bold else ""} '
             f'text-anchor="middle" dominant-baseline="central"{tr}>{s}</text>')
# chip: outline, pad slots coloured by kind
rect(0, 0, S, S, '#f4f4f4', 20)
COL = lambda n: '#96c3f0' if n in OUTS else '#aae196' if n in INS else '#f0aac8' if n.startswith('Vdd') else '#cdcdf0' if n.startswith('Gnd') else '#ffffff'
DP = 1700
for side, slots in (('B', BOTTOM), ('T', TOP), ('L', LEFT), ('R', RIGHT)):
    for i, n in enumerate(slots):
        a = PD + i * PITCH; lab = '' if n == 'gap' else n; fs = 300 if len(lab) <= 5 else 230
        if side == 'B': rect(a, 0, a + PITCH, DP, COL(n), 8); text(a + PITCH / 2, DP / 2 + 150, lab, fs, rot=True)
        elif side == 'T': rect(a, S - DP, a + PITCH, S, COL(n), 8); text(a + PITCH / 2, S - DP / 2 - 150, lab, fs, rot=True)
        elif side == 'L': rect(0, a, DP, a + PITCH, COL(n), 8); text(DP / 2 + 150, a + PITCH / 2, lab, fs)
        else: rect(S - DP, a, S, a + PITCH, COL(n), 8); text(S - DP / 2 - 150, a + PITCH / 2, lab, fs)
text(S / 2, S / 2, 'chip', 700)
for (x1, y1, x2, y2) in nf:
    rect(x1, y1, x2, y2, '#d8d8d8'); text((x1 + x2) / 2, (y1 + y2) / 2, '9 pF', 360, rot=(y2 - y1) > (x2 - x1))
for (x1, y1, x2, y2) in m6: rect(x1, y1, x2, y2, '#5a7fd6', 6)
for x, y, n in labs:
    if n == 'Vdd': text(x - 2900, y, 'Vdd = VddIo + VddCore', 300)
    if n == 'GND': text(x - 2900, y, 'GND = GndIo + GndCore', 300)
W, H = X1 - X0, Y1 - Y0
svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{W/12:.0f}" height="{H/12:.0f}" '
       f'viewBox="0 0 {W} {H}">\n<rect width="100%" height="100%" fill="white"/>\n' + '\n'.join(o) + '\n</svg>\n')
open('../report/fig/top_floorplan.svg', 'w').write(svg); print(W, H, len(nf), len(m6))
