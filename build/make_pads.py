"""Pad cells for chip.mag.  Drawn in the bottom-edge frame (x along the edge 0..PITCH, y = distance from the chip edge,
pad at y 0..PAD, rings at RY[...]); left/right copies of metal-only cells are made by the chip-level transform.
pad_out_side is drawn directly in the left-edge frame (x = distance from the edge) so its drv_out stays upright.
Cells: pad_out, pad_in, pad_out_side, pad_vddio, pad_gndio, pad_vddcore, pad_gndcore, pad_gap, pad_corner."""
import os, sys, re
B = os.path.dirname(os.path.abspath(__file__)); os.chdir(B); sys.path.insert(0, B)
from chip_plan import *
import make_drv as M

VIA_OFF = {'m4c': 110, 'm5c': 180, 'm6c': 250}                  # via stripes tying a ring's m3..m6 (20 wide)
M2C_OFF, M3C_OFF = 290, 40                                       # entry vias into a ring from below: m1->m2, m2->m3
LAY = ['m3', 'm4', 'm5', 'm6']                                    # rings: exactly four levels; m1/m2 stay free underneath

def entry(L_, ring, x1, x2, m1=True):
    """bottom frame: m2 (and m1) wire x1..x2 arriving from below rises into ring's m3 inside the ring"""
    y = RY[ring]; L_.R('m2', x1, y, x2, y + RING - 10); L_.R('m3c', x1 + 10, y + M3C_OFF, x2 - 10, y + M3C_OFF + 30)
    if m1: L_.R('m1', x1, y, x2, y + RING - 10); L_.R('m2c', x1 + 10, y + M2C_OFF, x2 - 10, y + M2C_OFF + 20)

def ladder_down(L_, a, b, y0):
    """bottom frame, x a..b: m6+m5 from the pad come down to m2+m1 over y0..y0+200 (vias offset, never stacked)"""
    L_.R('m6', a, PAD, b, y0 + 40); L_.R('m6c', a + 10, y0 + 5, b - 10, y0 + 35)
    L_.R('m5', a, PAD, b, y0 + 90); L_.R('m5c', a + 10, y0 + 55, b - 10, y0 + 85)
    L_.R('m4', a, y0 + 50, b, y0 + 140); L_.R('m4c', a + 10, y0 + 105, b - 10, y0 + 135)
    L_.R('m3', a, y0 + 100, b, y0 + 190); L_.R('m3c', a + 10, y0 + 155, b - 10, y0 + 185)
    L_.R('m2c', a + 10, y0 + 205, b - 10, y0 + 235)
    return y0 + 150                                              # m2 starts here, m1 from y0 + 200
PX0 = (PITCH - PAD) // 2                                          # 78

def ring_seg(L_, x1, x2, skip=None):
    """four rings across x1..x2 (bottom frame).  skip=(ring, layers, xa, xb): leave those layers out over xa..xb"""
    for n in RINGS:
        y = RY[n]
        for l in LAY + list(VIA_OFF):
            yy = (y, y + RING) if l in LAY else (y + VIA_OFF[l], y + VIA_OFF[l] + 20)
            e = 0 if l in LAY else 10                     # via stripes stop short of the cell edge (no contact abutment)
            if skip and skip[0] == n and l in skip[1]:
                L_.R(l, x1 + e, yy[0], skip[2], yy[1]); L_.R(l, skip[3], yy[0], x2 - e, yy[1])
            else: L_.R(l, x1 + e, yy[0], x2 - e, yy[1])

def pad(L_, x0=PX0, y0=0):
    """56 um stack m1..m6, vias only in the 55-lambda frame outside the 46 um glass opening"""
    for l in ('m1', 'm2', 'm3', 'm4', 'm5', 'm6'): L_.R(l, x0, y0, x0 + PAD, y0 + PAD)
    for (l, o, w) in (('m2c', 3, 6), ('m3c', 12, 6), ('m4c', 21, 6), ('m5c', 30, 6), ('m6c', 39, 8)):
        a, b = x0 + o, x0 + PAD - o
        L_.R(l, a, y0 + o, b, y0 + o + w); L_.R(l, a, y0 + PAD - o - w, b, y0 + PAD - o)          # bottom / top
        L_.R(l, a, y0 + o + w + 4, a + w, y0 + PAD - o - w - 4)                                     # left (gap at corners)
        L_.R(l, b - w, y0 + o + w + 4, b, y0 + PAD - o - w - 4)                                     # right
    g = (PAD - GLASS) // 2
    L_.R('glass', x0 + g, y0 + g, x0 + g + GLASS, y0 + g + GLASS)

def power(name, ring, grid=False):
    L_ = M.L(); pad(L_)
    ring_seg(L_, 0, PITCH)
    a, b = PX0 + 40, PX0 + PAD - 40
    if ring == 'VddIo':                                          # adjacent ring: straight m5 + m6
        for l in ('m5', 'm6'): L_.R(l, a, PAD, b, RY['VddIo'] + 10)
    else:                                                        # m5/m6 from the pad, down to m1/m2 to cross under rings
        y2 = ladder_down(L_, a, b, RY['VddIo'] - 300)
        L_.R('m2', a, y2, b, RY[ring]); L_.R('m1', a, y2 + 50, b, RY[ring]); entry(L_, ring, a, b)
    if grid:                                                     # VddCore grid strap: m1 + m2 under GndCore to the cell edge
        s1, s2 = PITCH // 2 - STRAP // 2, PITCH // 2 + STRAP // 2
        L_.R('m2', s1, RY['VddCore'], s2, D); L_.R('m1', s1, RY['VddCore'], s2, D)
    L_.lab.append((ring, PITCH // 2, PAD // 2, 'm6'))
    save(L_, name)

def gap():
    L_ = M.L(); ring_seg(L_, 0, PITCH); save(L_, 'pad_gap')

def corner():
    """bottom-left corner, D x D: each ring turns 90 degrees"""
    L_ = M.L()
    for n in RINGS:
        y = RY[n]
        for l in LAY:
            L_.R(l, y, y, D, y + RING); L_.R(l, y, y, y + RING, D)
        for l, o in VIA_OFF.items():
            L_.R(l, y + o, y + o, D - 10, y + o + 20)                  # horizontal stripe
            L_.R(l, y + o, y + o + 30, y + o + 20, D - 10)             # vertical stripe, gap at the turn
    save(L_, 'pad_corner')

def save(L_, name, uses=()):
    if os.path.exists(name + '.mag'): os.remove(name + '.mag')
    if uses:
        o = ['magic', 'tech scmos', 'timestamp 0']
        for (cn, ci, T) in uses:
            bb = bbox(cn); a, b, c, d, e, f = T
            X = [a * bb[0] + b * bb[1] + c, a * bb[2] + b * bb[3] + c]; Y = [d * bb[0] + e * bb[1] + f, d * bb[2] + e * bb[3] + f]
            o += [f'use {cn} {ci}', 'timestamp 0', 'transform ' + ' '.join(map(str, T)), f'box {min(X)} {min(Y)} {max(X)} {max(Y)}']
        o.append('<< end >>'); open(name + '.mag', 'w').write('\n'.join(o) + '\n')
    M.magic(L_.tcl(name), name + '_gen')

def bbox(cn):
    x1 = y1 = 10**9; x2 = y2 = -10**9; cur = None
    for line in open(cn + '.mag'):
        t = line.split()
        if t[:1] == ['<<']: cur = t[1]; continue
        if t[:1] == ['rect'] and cur not in ('checkpaint', 'labels'):
            a, b, c, d = map(int, t[1:5]); x1, y1, x2, y2 = min(x1, a), min(y1, b), max(x2, c), max(y2, d)
        if t[:1] == ['box'] and cur is None:
            a, b, c, d = map(int, t[1:5]); x1, y1, x2, y2 = min(x1, a), min(y1, b), max(x2, c), max(y2, d)
    return x1, y1, x2, y2

# terminal positions (cell frame) used by make_chip.py
IN_X = 182                     # pad_out: core signal arrives on m1 x IN_X..IN_X+12 at the cell's inner edge (y = D)
OUT_X = 457                    # pad_in: buffered signal leaves on m1 x OUT_X..OUT_X+12 at y = D
SIDE_Y = 740                   # pad_out_side: core signal arrives on m1 y SIDE_Y..SIDE_Y+12 at x = D

def drv_rail(L_, info, dx, dy, side=False):
    """VddIo (m2) and GndIo (m1 + m2c stripe) connectors from the driver's top rails to the rings"""
    yV, yG = dy + info['yV'], dy + info['yG']
    return yV, yG

def pad_out():
    info = M.sym_pad()
    L_ = M.L(); pad(L_); ring_seg(L_, 0, PITCH)
    dx, dy = 100, RY['VddIo'] - GAP_RING - info['TOP']             # driver top exactly 10 um below the VddIo ring
    assert dy >= PAD + GAP_PAD and dx + info['XL'] >= 40 and dx + info['XR'] <= PITCH - 40
    xo = dx + info['OUT'][0]
    L_.R('m2', xo, PAD - 10, xo + 10, dy + 10)                                          # output -> pad
    top = dy + info['TOP']
    L_.R('m2', 400, dy + info['yV'], dx + info['XR'], RY['VddIo']); entry(L_, 'VddIo', 400, dx + info['XR'], m1=False)
    L_.R('m1', 250, dy + info['yG'], 380, RY['GndIo']); entry(L_, 'GndIo', 250, 380)   # GndIo: m1 under VddIo
    xi = dx + info['xin']                                                               # driver input (m3) top
    L_.R('m3', min(xi, IN_X), top - 6, max(xi + 6, IN_X + 22), top + 46)
    L_.R('m1', IN_X, top + 34, IN_X + 12, D); L_.R('m2c', IN_X + 3, top + 37, IN_X + 8, top + 42)
    L_.R('m2', IN_X, top + 34, IN_X + 22, top + 46); L_.R('m3c', IN_X + 14, top + 37, IN_X + 19, top + 42)
    L_.lab.append(('pad', PITCH // 2, PAD // 2, 'm6'))
    save(L_, 'pad_out', [('drv_out', 'drv', (1, 0, dx, 0, 1, dy))])
    return info, dx, dy

def pad_in():
    info = M.sym_in()
    L_ = M.L(); pad(L_); ring_seg(L_, 0, PITCH)
    dx, dy = 100, RY['VddIo'] - GAP_RING - info['TOP']
    top = dy + info['TOP']
    xa = dx + info['XIN']
    L_.R('m3', xa, PAD - 10, xa + 6, dy + 6)                                            # pad -> driver input (m3)
    xo = dx + info['OUT'][0]
    L_.R('m3', xo, top - 6, xo + 12, top + 56); L_.R('m3c', xo + 4, top + 47, xo + 9, top + 52)
    L_.R('m2', xo, top + 44, OUT_X + 12, top + 56); L_.R('m2c', OUT_X + 4, top + 47, OUT_X + 9, top + 52)
    L_.R('m1', OUT_X, top + 44, OUT_X + 12, D)
    L_.R('m2', 520, dy + info['yV'], dx + info['XR'], RY['VddIo']); entry(L_, 'VddIo', 520, dx + info['XR'], m1=False)
    L_.R('m1', 200, dy + info['yG'], 400, RY['GndIo']); entry(L_, 'GndIo', 200, 400)
    L_.lab.append(('pad', PITCH // 2, PAD // 2, 'm6'))
    save(L_, 'pad_in', [('drv_in', 'drv', (1, 0, dx, 0, 1, dy))])
    return info, dx, dy

def pad_out_side():
    """left-edge output pad: metal in the left frame (x = distance from the edge), drv_out upright"""
    info = M.sym_pad()
    B_ = M.L(); pad(B_); ring_seg(B_, 0, PITCH)
    L_ = M.L(); L_.r = [(l, b, a, d, c) for (l, a, b, c, d) in B_.r]             # swap x <-> y
    dx = RY['VddIo'] - GAP_RING - info['XR']; dx -= dx % 10                         # keep the poly grid
    dy = 60
    assert dx + info['XL'] >= PAD + GAP_PAD and dy + info['TOP'] <= PITCH - 40, (dx, info)
    xo = dx + info['OUT'][0]
    L_.R('m2', xo, 30, xo + 10, dy + 10); L_.R('m2', PAD - 10, 30, xo + 10, 40); L_.R('m2', PAD - 10, 30, PAD, PX0 + 40)   # output -> pad
    yv, yg = dy + info['yV'], dy + info['yG']                                          # rails are 16 tall
    L_.R('m2', dx + info['XR'] - 20, yv, RY['VddIo'] + RING - 10, yv + 16)             # VddIo
    L_.R('m3c', RY['VddIo'] + M3C_OFF, yv + 3, RY['VddIo'] + M3C_OFF + 30, yv + 13)
    L_.R('m1', dx + info['XR'] - 20, yg, RY['GndIo'] + RING - 10, yg + 16)             # GndIo: m1 under VddIo
    L_.R('m2', RY['GndIo'], yg, RY['GndIo'] + RING - 10, yg + 16)
    L_.R('m2c', RY['GndIo'] + M2C_OFF, yg + 3, RY['GndIo'] + M2C_OFF + 20, yg + 13)
    L_.R('m3c', RY['GndIo'] + M3C_OFF, yg + 3, RY['GndIo'] + M3C_OFF + 30, yg + 13)
    xi = dx + info['xin']; top = dy + info['TOP']
    L_.R('m3', xi, top - 6, xi + 25, SIDE_Y + 12)
    L_.R('m2', xi, SIDE_Y, xi + 25, SIDE_Y + 12); L_.R('m3c', xi + 17, SIDE_Y + 3, xi + 22, SIDE_Y + 8)
    L_.R('m2c', xi + 3, SIDE_Y + 3, xi + 8, SIDE_Y + 8); L_.R('m1', xi, SIDE_Y, D, SIDE_Y + 12)
    L_.lab.append(('pad', PAD // 2, PITCH // 2, 'm6'))
    save(L_, 'pad_out_side', [('drv_out', 'drv', (1, 0, dx, 0, 1, dy))])
    return info, dx, dy

if __name__ == '__main__':
    names = sys.argv[1:] or ['pad_vddio', 'pad_gndio', 'pad_vddcore', 'pad_gndcore', 'pad_gap',
                             'pad_corner', 'pad_out', 'pad_in', 'pad_out_side']
    for n in names:
        if n == 'pad_vddio': power(n, 'VddIo')
        elif n == 'pad_gndio': power(n, 'GndIo')
        elif n == 'pad_vddcore': power(n, 'VddCore', grid=True)
        elif n == 'pad_gndcore': power(n, 'GndCore')
        elif n == 'pad_gap': gap()
        elif n == 'pad_corner': corner()
        else: print(n, globals()[n]())
        c, e = M.drc(n, 20); print(n, 'DRC', c, [(b, w[:90]) for b, w in e[:8]])
