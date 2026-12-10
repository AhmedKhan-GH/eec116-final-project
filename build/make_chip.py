"""chip.mag: pad ring (12 per side), core, VddCore / GndCore m6 straps, and pad-to-core signal routing
(m3 vertical, m4 horizontal; vias offset, never stacked).  Run make_pads.py first."""
import os, sys, re, itertools
B = os.path.dirname(os.path.abspath(__file__)); os.chdir(B); sys.path.insert(0, B)
from chip_plan import *
import make_drv as M
from make_pads import IN_X, OUT_X, SIDE_Y, bbox, save

L_ = M.L(); R = L_.R; uses = []
CELL = {'VddIo': 'pad_vddio', 'GndIo': 'pad_gndio', 'VddCore': 'pad_vddcore', 'GndCore': 'pad_gndcore', 'gap': 'pad_gap'}
def cell_for(n, side, j):
    if n in CELL: return CELL[n]
    if side in 'LR': return 'pad_out_side'
    return 'pad_out' if n in OUTS else 'pad_in'

# ---------------- placement ----------------
for i, n in enumerate(BOTTOM): uses.append((cell_for(n, 'B', i), f'b{i}', (1, 0, D + i * PITCH, 0, 1, 0)))
for i, n in enumerate(TOP): uses.append((cell_for(n, 'T', i), f't{i}', (1, 0, D + i * PITCH, 0, -1, CH)))
for j, n in enumerate(LEFT):
    c = cell_for(n, 'L', j)
    uses.append((c, f'l{j}', (1, 0, 0, 0, 1, D + j * PITCH) if c == 'pad_out_side' else (0, 1, 0, 1, 0, D + j * PITCH)))
for j, n in enumerate(RIGHT):
    c = cell_for(n, 'R', j)
    uses.append((c, f'r{j}', (-1, 0, CW, 0, 1, D + j * PITCH) if c == 'pad_out_side' else (0, -1, CW, 1, 0, D + j * PITCH)))
uses += [('pad_corner', 'cbl', (1, 0, 0, 0, 1, 0)), ('pad_corner', 'cbr', (-1, 0, CW, 0, 1, 0)),
         ('pad_corner', 'ctl', (1, 0, 0, 0, -1, CH)), ('pad_corner', 'ctr', (-1, 0, CW, 0, -1, CH)),
         ('core', 'core', (1, 0, CORE_X, 0, 1, CORE_Y))]
CX0, CY0 = CORE_X, CORE_Y
def C(x, y): return CX0 + x, CY0 + y          # core-local -> chip

# ---------------- power grid ----------------
# VddCore strap: the grid pads deliver it on m1 + m2 under the GndCore ring; climb to m6 just inside the ring
def ladder_up(xe, sgn):
    at = lambda o: xe + sgn * o
    for (l, o1, o2) in (('m2', 0, 60), ('m3', 10, 110), ('m4', 60, 160), ('m5', 110, 210)):
        R(l, min(at(o1), at(o2)), VSTRAP_Y, max(at(o1), at(o2)), VSTRAP_Y + STRAP)
    for (v, o) in (('m3c', 20), ('m4c', 70), ('m5c', 120), ('m6c', 170)):
        R(v, min(at(o), at(o + 30)), VSTRAP_Y + 10, max(at(o), at(o + 30)), VSTRAP_Y + STRAP - 10)
ladder_up(D, +1); ladder_up(CW - D, -1)
R('m6', D + 160, VSTRAP_Y, CW - D - 160, VSTRAP_Y + STRAP)
R('m6', D, GSTRAP_Y, CW - D, GSTRAP_Y + STRAP)                     # GndCore strap (touches the inner ring)
def landing(xa, xb, y0, xcore):
    """via ladder m2 -> m6 over xa..xb (chip), y0..y0+STRAP; m2 reaches the core's power strap at xcore"""
    lo, hi = min(xa, xb, xcore), max(xa, xb, xcore)
    R('m2', lo, y0, hi, y0 + STRAP)
    xs = sorted((xa, xb)); w = (xs[1] - xs[0]) // 4
    for k, (vc, ml) in enumerate((('m3c', 'm3'), ('m4c', 'm4'), ('m5c', 'm5'), ('m6c', None))):
        a = xs[0] + k * w; R(vc, a + 4, y0 + 10, a + w - 4, y0 + STRAP - 10)
        if ml: R(ml, xs[0] + k * w, y0, xs[1], y0 + STRAP)
# core Vdd m2 strap at core x 1545..1553 (y 0..1116); GND m2 strap at x -30..-22 (y 85..1031)
landing(C(1560, 0)[0], C(1720, 0)[0], VSTRAP_Y, C(1545, 0)[0])
landing(C(-200, 0)[0], C(-40, 0)[0], GSTRAP_Y, C(-22, 0)[0])

# ---------------- routing helpers ----------------
W3 = 6
def v3(x, y1, y2, w=W3): R('m3', x, min(y1, y2), x + w, max(y1, y2))
def h4(y, x1, x2, w=W3): R('m4', min(x1, x2), y, max(x1, x2), y + w)
def v4(x, y1, y2, w=W3): R('m4', x, min(y1, y2), x + w, max(y1, y2))
def via34(x, y): R('m3', x, y, x + W3, y + W3); R('m4', x, y, x + W3, y + W3); R('m4c', x, y, x + 5, y + 5)
def up_from_m1_vert(x, y_edge, s):
    """pad m1 terminal x..x+12 ending at y_edge, pointing into the chip by s=+1/-1 -> returns m3 x, y start"""
    y1 = y_edge + s * 40
    R('m1', x, min(y_edge, y1), x + 12, max(y_edge, y1))
    yc = y_edge + s * 28
    R('m2c', x + 3, yc - 2, x + 8, yc + 3); R('m2', x, yc - 6, x + 24, yc + 6); R('m3c', x + 16, yc - 2, x + 21, yc + 3)
    v3(x + 15, yc - s * 3, yc + s * 20)
    return x + 15, yc + s * 20
def up_from_m1_horiz(y, x_edge, s):
    """side pad m1 terminal y..y+12 ending at x_edge, pointing into the chip by s -> m4 start (x, y)"""
    x1 = x_edge + s * 30
    R('m1', min(x_edge, x1), y, max(x_edge, x1), y + 12)
    def at(o): return x_edge + s * o
    R('m2c', min(at(18), at(23)), y + 3, max(at(18), at(23)), y + 8); R('m2', min(at(15), at(45)), y, max(at(15), at(45)), y + 12)
    R('m3c', min(at(35), at(40)), y + 3, max(at(35), at(40)), y + 8); R('m3', min(at(32), at(60)), y, max(at(32), at(60)), y + 12)
    R('m4c', min(at(50), at(55)), y + 3, max(at(50), at(55)), y + 8); R('m4', min(at(47), at(60)), y, max(at(47), at(60)), y + 12)
    return at(60), y + 3

def channel(nets, ybase, step, sense):
    """nets: name -> (x_pad, x_core).  sense=+1: pads below (bottom channel), -1: pads above (top channel).
    Order tracks so a pad-side m3 vertical never overlaps a core-side m3 vertical of another net (10-lambda window)."""
    names = list(nets)
    for perm in itertools.permutations(names) if len(names) <= 8 else [None]:
        order = perm or sorted(names, key=lambda n: nets[n][0])
        ys = {n: ybase + sense * step * k for k, n in enumerate(order)}
        ok = True
        for a in names:
            for b in names:
                if a != b and abs(nets[a][0] - nets[b][1]) < W3 + 4:
                    # pad vertical of a spans pad..ys[a]; core vertical of b spans ys[b]..core
                    if sense * (ys[b] - ys[a]) < 0: ok = False
        if ok: return ys
    # fall back: greedy topological order
    import graphlib
    g = {n: set() for n in names}
    for a in names:
        for b in names:
            if a != b and abs(nets[a][0] - nets[b][1]) < W3 + 4: g[b].add(a)      # a's track first (nearer pads)
    order = list(graphlib.TopologicalSorter(g).static_order())
    return {n: ybase + sense * step * k for k, n in enumerate(order)}

LAB = []
# ---------------- bottom: acc0..7, zero (outputs), clk (input) ----------------
nets, core_end = {}, {}
for i, n in enumerate(BOTTOM):
    if n in OUTS: nets[n] = [D + i * PITCH + IN_X + 15, None]
    elif n in INS: nets[n] = [D + i * PITCH + OUT_X + 15, None]
for b in range(8): nets[f'acc{b}'][1] = C(15 + 170 * b, 0)[0]
# zero: m3 jog right, m4 up-and-over is avoided: m4 east at the pin row to a lane right of the core, m3 down
XZ = C(1600, 0)[0]
R('m3', *C(1375, 214), *C(1395, 219)); R('m4c', *C(1390, 214), *C(1395, 219)); R('m4', *C(1389, 213), XZ + W3, C(0, 219)[1])
via34(XZ, C(0, 213)[1]); nets['zero'][1] = XZ
# clk: m2 straight down from the core stub, m3 below the core
R('m2', *C(1360, -40), *C(1364, 60)); R('m2', *C(1359, -40), *C(1366, -28)); R('m3c', *C(1360, -38), *C(1365, -33))
nets['clk'][1] = C(1360, 0)[0]
ys = channel(nets, D + 120, 20, +1)
for n, (xp, xc) in nets.items():
    i = BOTTOM.index(n); xt = D + i * PITCH + (IN_X if n in OUTS else OUT_X)
    x3, y3 = up_from_m1_vert(xt, D, +1)
    y = ys[n]; v3(x3, y3, y + W3); via34(x3, y)
    if n.startswith('acc'):
        v3(xc, y, C(0, 33)[1], w=5); via34(xc, y); top = None
    elif n == 'zero':
        v3(xc, y, C(0, 219)[1]); via34(xc, y)
    else:
        v3(xc, y, C(0, -33)[1], w=5); via34(xc, y)
    h4(y, x3, xc)
# ---------------- top: in0..7, clear ----------------
nets = {}
for i, n in enumerate(TOP):
    if n in INS: nets[n] = [D + i * PITCH + OUT_X + 15, C(73 + 170 * int(n[2]), 0)[0] if n != 'clear' else C(1433, 0)[0]]
ys = channel(nets, CH - D - 120, 20, -1)
for n, (xp, xc) in nets.items():
    i = TOP.index(n); xt = D + i * PITCH + OUT_X
    x3, y3 = up_from_m1_vert(xt, CH - D, -1)
    y = ys[n]; v3(x3, y3, y); via34(x3, y)
    v3(xc, C(0, 1083)[1], y + W3, w=5); via34(xc, y)
    h4(y, x3, xc)
# ---------------- sides: max0..3 (left), max4..7 (right) ----------------
for side, slots, s in (('L', LEFT, +1), ('R', RIGHT, -1)):
    k = 0
    for j, n in enumerate(slots):
        if not n.startswith('max'): continue
        b = int(n[3]); yp = D + j * PITCH + SIDE_Y
        x4, y4 = up_from_m1_horiz(yp, D if side == 'L' else CW - D, s)
        lane = C(-120 - 30 * k, 0)[0] if side == 'L' else C(1650 + 30 * k, 0)[0]
        yt = C(0, (200 - 10 * b) if side == 'L' else (170 + 10 * (b - 4)))[1]       # core-local m4 track
        h4(yp, x4, lane); via34(lane, yp); v3(lane, yp, yt); via34(lane, yt)
        px = C(27 + 170 * b, 0)[0]
        R('m4c', px, C(0, 214)[1], px + 5, C(0, 219)[1]); v4(px, yt, C(0, 219)[1], w=5)
        h4(yt, lane, px + 5, w=5)
        k += 1
# ---------------- labels ----------------
def pad_center(side, idx):
    if side == 'B': return D + idx * PITCH + PITCH // 2, PAD // 2
    if side == 'T': return D + idx * PITCH + PITCH // 2, CH - PAD // 2
    if side == 'L': return PAD // 2, D + idx * PITCH + PITCH // 2
    return CW - PAD // 2, D + idx * PITCH + PITCH // 2
for side, slots in (('B', BOTTOM), ('T', TOP), ('L', LEFT), ('R', RIGHT)):
    for i, n in enumerate(slots):
        if n in OUTS or n in INS: x, y = pad_center(side, i); L_.lab.append((n, x, y, 'm6'))
for n in RINGS: L_.lab.append((n, RY[n] + RING // 2, CH // 2, 'm6'))
save(L_, 'chip', uses)
print('chip', CW, CH)
