"""drv_out (output pad driver, 4 stages) and drv_in (input pad buffer, 2 stages).
Every transistor array is a block of vertical poly fingers on the 10-lambda grid (dummy poly at both ends) inside its own
tap ring (p+ ring on GndIo around NMOS, n+ ring on VddIo around PMOS).  Gates are tied by m1 over the poly contacts,
drains by an m2 bus under the array, sources run straight into the ring.  Stage-to-stage wiring is metal3.
Cell frame: y = 0 is the pad side, the top edge carries the GndIo (m1) and VddIo (m2) rails toward the power rings."""
import os, sys, subprocess, re
B = os.path.dirname(os.path.abspath(__file__)); os.chdir(B); sys.path.insert(0, B)
TECH = B + '/SCN6M_DEEP.09.tech27'
HEAD = f'tech load "{TECH}"\nsnap lambda\n'

def magic(script, name):
    open(name + '.tcl', 'w').write(script)
    r = subprocess.run(['timeout', '1200', 'magic', '-dnull', '-noconsole', name + '.tcl'], capture_output=True, text=True)
    open(name + '.log', 'w').write(r.stdout + r.stderr); return r.stdout + r.stderr

class L:
    def __init__(s): s.r, s.lab = [], []
    def R(s, l, x1, y1, x2, y2): s.r.append((l, min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))
    def tcl(s, name, pre=''):
        o = [HEAD.strip(), pre + f'load {name}' if not pre else pre.strip()]
        for (l, a, b, c, d) in s.r:
            if c > a and d > b: o.append(f'box {a} {b} {c} {d}; paint {l}')
        for (n, x, y, l) in s.lab: o.append(f'box {x} {y} {x} {y}; label {n} c {l}')
        o += ['box 0 0 0 0', f'save {name}', 'quit -noprompt']
        return '\n'.join(o) + '\n'

def block(L_, kind, n, h, x0, y0):
    """n fingers of height h at block origin (x0, y0) = outer corner of the tap ring.  Returns terminal info."""
    R = lambda l, a, b, c, d: L_.R(l, x0 + a, y0 + b, x0 + c, y0 + d)
    Wb, Hb = 10 * n + 46, h + 61
    diff, con, tap, well = ('ndiff', 'ndc', 'psc', 'pwell') if kind == 'n' else ('pdiff', 'pdc', 'nsc', 'nwell')
    # tap ring: m1 frame 8 wide with a 4-wide tap contact centred in it
    for (a, b, c, d) in ((0, 0, Wb, 8), (0, Hb - 8, Wb, Hb), (0, 8, 8, Hb - 8), (Wb - 8, 8, Wb, Hb - 8)): R('m1', a, b, c, d)
    R(tap, 2, 2, Wb - 2, 6); R(tap, 2, Hb - 6, Wb - 2, Hb - 2); R(tap, 2, 10, 6, Hb - 10); R(tap, Wb - 6, 10, Wb - 2, Hb - 10)
    R(well, -6, -6, Wb + 6, Hb + 6)
    Yd = 24
    for k in range(n + 2): R('poly', 20 + 10 * k, Yd - 3, 22 + 10 * k, Yd + h + 11)
    R(diff, 23, Yd, 10 * n + 29, Yd + h)
    drains = []
    for k in range(n + 1):
        c = 24 + 10 * k
        R(con, c, Yd, c + 4, Yd + h)
        if k % 2 == 0: R('m1', c, 8, c + 4, Yd + h)                       # source -> ring
        else:
            R('m1', c, 14, c + 4, Yd + h); R('m1', c, 14, c + 5, 19); R('m2c', c, 14, c + 5, 19); drains.append(c)
    for k in range(1, n + 1):                                                # gate contacts on top
        x = 20 + 10 * k; R('poly', x - 2, Yd + h + 5, x + 4, Yd + h + 11); R('pc', x - 1, Yd + h + 6, x + 3, Yd + h + 10)
    R('m1', 29, Yd + h + 6, 10 * n + 23, Yd + h + 10)
    R('m1', 29, Yd + h + 6, 34, Yd + h + 23); R('m2c', 29, Yd + h + 18, 34, Yd + h + 23)
    R('m2', 29, Yd + h + 18, 44, Yd + h + 23); R('m3c', 39, Yd + h + 18, 44, Yd + h + 23)
    xd = drains[-1] + 10
    R('m2', drains[0], 14, xd + 5, 19); R('m3c', xd, 14, xd + 5, 19)
    return dict(W=Wb, H=Hb, g=(x0 + 39, y0 + Yd + h + 18), d=(x0 + xd, y0 + 14), x0=x0, y0=y0, kind=kind, n=n, h=h)

def m3(L_, pts, w=6):
    """metal3 path through points (x, y) = lower-left of a w-wide wire"""
    for (a, b), (c, d) in zip(pts, pts[1:]): L_.R('m3', min(a, c), min(b, d), max(a, c) + w, max(b, d) + w)

def chain(name, stages, outdir='out'):
    """stages: list of (Pn, Ph, Nn, Nh).  Stages 1..k-1 sit side by side in row A (N then P); for drv_out the last stage
    is split onto two rows below (PMOS, then NMOS at the pad side) with >= 100 lambda between the guard rings."""
    L_ = L(); big = name == 'drv_out'
    rowA = stages[:-1] if big else stages
    yA = 440 if big else 40
    x = 0; A = []
    for (Pn, Ph, Nn, Nh) in rowA:
        bn = block(L_, 'n', Nn, Nh, x, yA); x += bn['W'] + 34; x = (x + 9) // 10 * 10
        bp = block(L_, 'p', Pn, Ph, x, yA); x += bp['W'] + 34; x = (x + 9) // 10 * 10
        A.append((bn, bp))
    xr = x - 34                                                      # right end of row A
    topA = yA + max(max(bn['H'], bp['H']) for bn, bp in A)
    yT = topA + 10                                                   # top m3 buses
    yG, yV = yT + 17, yT + 43                                        # GndIo m1 rail y..y+16, VddIo m2 rail y..y+16
    yB = yA - 15                                                     # bottom m3 buses (drains of row-A stages)
    XL, XR = -30, max(xr, 560) + 40
    XR += (-(XR - XL)) % 10
    # rails
    L_.R('m1', XL, yG, XR, yG + 16); L_.R('m2', XL, yV, XR, yV + 16)
    TOP = yV + 16
    # row-A power risers: N ring -> GndIo (m1), P ring -> VddIo (m1 tab + m2 riser)
    for bn, bp in A:
        xn = bn['x0'] + bn['W'] - 20; L_.R('m1', xn, yA + bn['H'] - 8, xn + 10, yG + 16)
        xp = bp['x0'] + bp['W'] - 20; L_.R('m1', xp, yA + bp['H'], xp + 10, yA + bp['H'] + 10)
        L_.R('m2c', xp + 2, yA + bp['H'] + 4, xp + 7, yA + bp['H'] + 9); L_.R('m2', xp, yA + bp['H'] + 3, xp + 10, yV + 16)
    # input: m3 from the top edge to stage-1 gates
    g = lambda b: b['g']; d = lambda b: b['d']
    bn, bp = A[0]
    m3(L_, [(g(bn)[0], g(bn)[1]), (g(bn)[0], yT)]); m3(L_, [(g(bp)[0], g(bp)[1]), (g(bp)[0], yT)])
    m3(L_, [(g(bn)[0], yT), (g(bp)[0], yT)])
    xin = (g(bn)[0] + g(bp)[0]) // 2 + 3
    # stage k drains (bottom bus) -> gap riser -> stage k+1 gates (top bus)
    for i in range(len(A) - 1):
        bn, bp = A[i]; cn, cp = A[i + 1]
        xg = cn['x0'] - 20                                             # gap between stage i P block and stage i+1 N block
        m3(L_, [(d(bn)[0], d(bn)[1]), (d(bn)[0], yB)]); m3(L_, [(d(bp)[0], d(bp)[1]), (d(bp)[0], yB)])
        m3(L_, [(d(bn)[0], yB), (xg, yB), (xg, yT)])
        m3(L_, [(g(cn)[0], g(cn)[1]), (g(cn)[0], yT)]); m3(L_, [(g(cp)[0], g(cp)[1]), (g(cp)[0], yT)])
        m3(L_, [(xg, yT), (g(cp)[0], yT)])
    bn, bp = A[-1]
    if big:
        Pn, Ph, Nn, Nh = stages[-1]
        sn = block(L_, 'n', Nn, Nh, 0, 0)
        sp = block(L_, 'p', Pn, Ph, 170, sn['H'] + 110)
        assert sp['y0'] - sn['H'] >= 100
        y3 = yA - 30
        m3(L_, [(d(bn)[0], d(bn)[1]), (d(bn)[0], y3)]); m3(L_, [(d(bp)[0], d(bp)[1]), (d(bp)[0], y3)])
        m3(L_, [(g(sn)[0], y3), (d(bp)[0], y3)])
        m3(L_, [(g(sp)[0], g(sp)[1]), (g(sp)[0], y3)]); m3(L_, [(g(sn)[0], g(sn)[1]), (g(sn)[0], y3)])
        # output: S4P drain bus -> right -> down; S4N drain bus -> right to the same m2 column
        xo = 560
        assert xo > sp['x0'] + sp['W'] + 4 and xo + 10 < XR
        L_.R('m2', sp['x0'] + 20, sp['y0'] + 14, xo + 10, sp['y0'] + 19); L_.R('m2', sn['x0'] + 20, 14, xo + 10, 19)
        L_.R('m2', xo, 0, xo + 10, sp['y0'] + 19)
        # S4P -> VddIo: m1 tab right, m2 riser ; S4N -> GndIo: m1 tab left, m1 riser up the left edge
        tp = sp['y0'] + sp['H']
        L_.R('m1', sp['x0'] + sp['W'] - 8, tp - 8, XR - 10, tp); L_.R('m2c', XR - 17, tp - 7, XR - 12, tp - 2)
        L_.R('m2', XR - 20, tp - 8, XR - 10, yV + 16)
        L_.R('m1', XL, 0, sn['x0'] + 8, 8); L_.R('m1', XL, 0, XL + 10, yG + 16)
        OUT = (xo, 0, xo + 10, 10)
    else:
        # input buffer: output = stage-2 drains -> m3 riser to the top edge (right of row A)
        xo = xr + 10
        m3(L_, [(d(bn)[0], d(bn)[1]), (d(bn)[0], yB)]); m3(L_, [(d(bp)[0], d(bp)[1]), (d(bp)[0], yB)])
        m3(L_, [(d(bn)[0], yB), (xo, yB), (xo, TOP - 6)])
        # input from the pad side: m3 up the left edge to the stage-1 top bus
        m3(L_, [(XL + 15, 0), (XL + 15, yT), (g(A[0][0])[0], yT)])
        OUT = (xo, TOP - 6, xo + 6, TOP)
        L_.R('m1', XL, yG, XL + 10, yG + 16)
    if big: L_.R('m3', xin, yT, xin + 6, TOP)                                 # input reaches the top edge
    # labels
    if big:
        L_.lab += [('A', xin + 3, TOP - 2, 'm3'), ('Y', xo + 5, 2, 'm2')]
    else:
        L_.lab += [('A', XL + 18, 2, 'm3'), ('Y', xo + 3, TOP - 2, 'm3')]
    L_.lab += [('GndIo', XL + 5, yG + 8, 'm1'), ('VddIo', XL + 5, yV + 8, 'm2')]
    if os.path.exists(name + '.mag'): os.remove(name + '.mag')
    magic(L_.tcl(name), name + '_gen')
    return dict(XL=XL, XR=XR, TOP=TOP, yG=yG, yV=yV, xin=xin if big else None, OUT=OUT)

def sym_pad(name='drv_out'):
    """Mirror-symmetric output driver on centre line C (pad side y = 0, rails on top).
    Row 1: N2 N1 | P1 P2   Row 2: N3 | P3   then P4, >= 100 lambda gap, N4 (P4 and N4 same width, centred).
    Each stage's N and P have the same finger count (2:1 width from finger height)."""
    L_ = L(); g = lambda b: b['g']; d = lambda b: b['d']
    C, gp = 283, 34                                   # C = 3 mod 10 keeps every block origin on the 10-lambda grid
    XL, XR = 0, 570
    # stage 4
    n4 = block(L_, 'n', 36, 36, C - 203, 10)
    p4 = block(L_, 'p', 36, 72, C - 203, 10 + n4['H'] + 100)
    assert p4['y0'] - (n4['y0'] + n4['H']) >= 100
    # row 2: stage 3
    y2 = 370
    n3 = block(L_, 'n', 12, 18, C - gp // 2 - 166, y2); p3 = block(L_, 'p', 12, 36, C + gp // 2, y2)
    # row 1: stages 1 (inner) and 2 (outer)
    y1 = 505
    n1 = block(L_, 'n', 1, 6, C - gp // 2 - 56, y1); p1 = block(L_, 'p', 1, 12, C + gp // 2, y1)
    n2 = block(L_, 'n', 2, 18, n1['x0'] - gp - 66, y1); p2 = block(L_, 'p', 2, 36, p1['x0'] + 56 + gp, y1)
    for b in (n1, n2, n3, n4, p1, p2, p3, p4): assert b['x0'] % 10 == 0 and b['x0'] - 6 > XL + 30 and b['x0'] + b['W'] + 6 < XR - 30
    top1 = y1 + max(b['H'] for b in (n1, n2, p1, p2))
    yT = top1 + 10; yG, yV = yT + 17, yT + 43; TOP = yV + 16
    yB1 = y1 - 15; yB2 = yB1 - 15; yB3 = y2 - 18
    assert yB2 > y2 + max(n3['H'], p3['H']) + 6 and yB3 > p4['y0'] + p4['H'] + 10
    # input: centre riser from the top edge -> stage-1 gates
    for b in (n1, p1): m3(L_, [g(b), (g(b)[0], yT)])
    m3(L_, [(g(n1)[0], yT), (g(p1)[0], yT)]); L_.R('m3', C - 3, yT, C + 3, TOP)
    # stage 1 drains -> yB1 -> gap risers -> stage-2 gates
    xgl, xgr = n1['x0'] - 20, p2['x0'] - 20
    for b in (n1, p1): m3(L_, [d(b), (d(b)[0], yB1)])
    m3(L_, [(xgl, yB1), (xgr, yB1)])
    m3(L_, [(xgl, yB1), (xgl, yT), (g(n2)[0], yT), g(n2)]); m3(L_, [(xgr, yB1), (xgr, yT), (g(p2)[0], yT), g(p2)])
    # stage 2 drains -> yB2 -> stage-3 gates
    for b in (n2, p2, n3, p3): m3(L_, [(d(b) if b in (n2, p2) else g(b)), ((d(b) if b in (n2, p2) else g(b))[0], yB2)])
    m3(L_, [(g(n3)[0], yB2), (d(p2)[0], yB2)])
    # stage 3 drains -> yB3 -> stage-4 gates (one riser through P4's gate landing down to N4's)
    for b in (n3, p3): m3(L_, [d(b), (d(b)[0], yB3)])
    m3(L_, [(g(p4)[0], yB3), (d(p3)[0], yB3)]); m3(L_, [(g(p4)[0], yB3), g(n4)])
    # output: P4 drains -> N4 drains (m3), N4 drain bus -> pad straight down the centre (m2)
    m3(L_, [d(p4), d(n4)])
    L_.R('m2', C - 5, 0, C + 5, n4['y0'] + 19)
    OUT = (C - 5, 0, C + 5, 10)
    # rails and side risers: GndIo m1 at the outer edges, VddIo m2 just inside
    L_.R('m1', XL, yG, XR, yG + 16); L_.R('m2', XL, yV, XR, yV + 16)
    for xg, xv in ((XL, XL + 20), (XR - 10, XR - 30)):
        L_.R('m1', xg, n4['y0'] + 20, xg + 10, yG + 16)
        L_.R('m2', xv, p4['y0'] + 20, xv + 10, yV + 16)
    def tab(b, side, kind, yy):       # m1 from a ring edge to the side riser (GndIo m1 / VddIo m2 via m2c)
        x_in = b['x0'] + 4 if side == 'L' else b['x0'] + b['W'] - 4
        if kind == 'G': x_out = XL if side == 'L' else XR
        else: x_out = XL + 20 if side == 'L' else XR - 20
        L_.R('m1', x_in, yy, x_out, yy + 10)
        if kind == 'V': xv = XL + 20 if side == 'L' else XR - 30; L_.R('m2c', xv + 2, yy + 2, xv + 8, yy + 8)
    for s in 'LR': tab(n4, s, 'G', n4['y0'] + 40); tab(p4, s, 'V', p4['y0'] + 40)
    tab(n3, 'L', 'G', y2 + 30); tab(p3, 'R', 'V', y2 + 30)
    for b in (n1, n2):                 # row 1 straight up into the rails
        xn = b['x0'] + b['W'] - 20; L_.R('m1', xn, b['y0'] + b['H'] - 8, xn + 10, yG + 16)
    for b in (p1, p2):
        xp = b['x0'] + b['W'] - 20; t = b['y0'] + b['H']
        L_.R('m1', xp, t, xp + 10, t + 10); L_.R('m2c', xp + 2, t + 4, xp + 7, t + 9); L_.R('m2', xp, t + 3, xp + 10, yV + 16)
    L_.lab += [('A', C, TOP - 2, 'm3'), ('Y', C, 2, 'm2'), ('GndIo', XL + 5, yG + 8, 'm1'), ('VddIo', XL + 5, yV + 8, 'm2')]
    if os.path.exists(name + '.mag'): os.remove(name + '.mag')
    magic(L_.tcl(name), name + '_gen')
    return dict(XL=XL, XR=XR, TOP=TOP, yG=yG, yV=yV, xin=C - 3, OUT=OUT)

def sym_in(name='drv_in'):
    """Mirror-symmetric input buffer on centre line C, one row: N2 N1 | P1 P2 (stage 1 inner, stage 2 outer).
    Input enters at the pad side (y = 0) on a centre m3 riser; output leaves the top edge on the centre line."""
    L_ = L(); g = lambda b: b['g']; d = lambda b: b['d']
    C, gp = 283, 34
    XL, XR = -30, 600
    y1 = 40
    n1 = block(L_, 'n', 1, 6, C - gp // 2 - 56, y1); p1 = block(L_, 'p', 1, 12, C + gp // 2, y1)
    n2 = block(L_, 'n', 1, 12, n1['x0'] - gp - 56, y1); p2 = block(L_, 'p', 1, 24, p1['x0'] + 56 + gp, y1)
    for b in (n1, n2, p1, p2): assert b['x0'] % 10 == 0 and b['x0'] - 6 > XL + 30 and b['x0'] + b['W'] + 6 < XR - 30
    top1 = y1 + max(b['H'] for b in (n1, n2, p1, p2))
    yT = top1 + 10; yT2 = yT + 12
    yG, yV = yT2 + 17, yT2 + 43; TOP = yV + 16
    yB1, yB2 = y1 - 15, y1 - 30
    # input: centre riser from the pad side (m2 under the bottom buses) -> stage-1 gate bus
    for b in (n1, p1): m3(L_, [g(b), (g(b)[0], yT)])
    m3(L_, [(g(n1)[0], yT), (g(p1)[0], yT)])
    L_.R('m3', C - 3, 0, C + 3, 6); L_.R('m3c', C - 3, 0, C + 2, 5); L_.R('m2', C - 3, 0, C + 3, yT + 6)
    L_.R('m3c', C - 3, yT, C + 2, yT + 5)
    # stage 1 drains -> yB1 -> gap risers -> yT2 bus -> stage-2 gates
    xgl, xgr = n1['x0'] - 20, p2['x0'] - 20
    m3(L_, [d(n1), (d(n1)[0], yB1), (xgl, yB1), (xgl, yT2)])
    m3(L_, [d(p1), (d(p1)[0], yB1), (xgr, yB1), (xgr, yT2)])
    for b in (n2, p2): m3(L_, [g(b), (g(b)[0], yT2)])
    m3(L_, [(g(n2)[0], yT2), (g(p2)[0], yT2)])
    # stage 2 drains joined on the bottom bus yB2 -> left riser to the top edge
    xol = n2['x0'] - 20
    m3(L_, [d(p2), (d(p2)[0], yB2), (xol, yB2), (xol, TOP)])
    m3(L_, [d(n2), (d(n2)[0], yB2)])
    # rails: N rings straight up to GndIo (m1), P rings up to VddIo (m1 tab, m2c, m2 riser)
    L_.R('m1', XL, yG, XR, yG + 16); L_.R('m2', XL, yV, XR, yV + 16)
    for b in (n1, n2):
        xn = b['x0'] + 10; L_.R('m1', xn, b['y0'] + b['H'] - 8, xn + 10, yG + 16)
    for b in (p1, p2):
        xp = b['x0'] + b['W'] - 20; t = b['y0'] + b['H']
        L_.R('m1', xp, t, xp + 10, t + 10); L_.R('m2c', xp + 2, t + 4, xp + 7, t + 9); L_.R('m2', xp, t + 3, xp + 10, yV + 16)
    L_.lab += [('A', C, 2, 'm3'), ('Y', xol + 3, TOP - 2, 'm3'), ('GndIo', XL + 5, yG + 8, 'm1'), ('VddIo', XL + 5, yV + 8, 'm2')]
    if os.path.exists(name + '.mag'): os.remove(name + '.mag')
    magic(L_.tcl(name), name + '_gen')
    return dict(XL=XL, XR=XR, TOP=TOP, yG=yG, yV=yV, XIN=C - 3, OUT=(xol, TOP - 6, xol + 6, TOP))

STAGES_PAD = [(1, 12, 1, 6), (2, 36, 2, 18), (12, 36, 12, 18), (36, 72, 36, 36)]   # (P fingers, h, N fingers, h)
STAGES_IN = [(1, 12, 1, 6), (1, 24, 1, 12)]
if __name__ == '__main__':
    print('drv_out', sym_pad()); print('drv_in', sym_in())

def drc(cell, maxn=60):
    """DRC count plus (box, why) for up to maxn errors"""
    s = HEAD + f'''load {cell}
select top cell
drc check
drc catchup
set n [drc list count total]
puts "N=$n"
for {{set i 0}} {{$i < $n && $i < {maxn}}} {{incr i}} {{ drc find; puts "BOX: [box values] :: [drc why]" }}
quit -noprompt
'''
    o = magic(s, cell + '_drc')
    n = int(re.search(r'N=(\d+)', o).group(1))
    errs = re.findall(r'BOX: (-?\d+ -?\d+ -?\d+ -?\d+) :: (.*)', o)
    return n, errs
