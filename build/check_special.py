#!/usr/bin/env python3
"""Special Nanometer-scale rule checker for the EEC116 final-project library (course tech SCN6M_DEEP.09).
usage: check_special.py cell.mag [--quiet]     (flattens subcells; handles transforms incl. y-flip)
Checks (1 lambda grid raster):
  P1 poly width 2 (contact pads may protrude <=2 per side, pad <=6 wide)   P2 vertical only (no horizontal poly run >6 wide)
  P3 long-edge spacing exactly 8 or >16 (spacing reduced by a contact pad is reported separately as PADSP, not failed)
  P4 every functional poly (contains a gate) has poly 8 away on both long sides for its whole length (interruptions <=3 allowed)
  P5 poly <=100 beyond a metal->poly contact (or total length <=100 when it has no contact)
  P6 poly cores on the 10-lambda grid ; W multiple of 10 ; abutment spacing 8 (or >16)
  W1 all NMOS/ndiff inside pwell, PMOS/pdiff inside nwell  W2 >=1 tap per 3 squares of well  W3 taps sit on a Vdd/GND rail
"""
import sys, re, math, os
def parse(fn, T=(1,0,0,0,1,0), lay=None, depth=0):
    lay = {} if lay is None else lay
    d = os.path.dirname(os.path.abspath(fn)); cur = None; pend = None
    for line in open(fn):
        t = line.split()
        if not t: continue
        if t[0] == '<<': cur = t[1]; continue
        if t[0] == 'rect' and cur not in (None, 'checkpaint', 'labels'):
            x1, y1, x2, y2 = map(int, t[1:5]); a, b, c, dd, e, f = T
            X = [a*x1 + b*y1 + c, a*x2 + b*y2 + c]; Y = [dd*x1 + e*y1 + f, dd*x2 + e*y2 + f]
            lay.setdefault(cur, []).append((min(X), min(Y), max(X), max(Y)))
        elif t[0] == 'use': pend = t[1]; cur = None
        elif t[0] == 'transform' and pend:
            m = list(map(int, t[1:7]))
            a, b, c, dd, e, f = T; A, B, C, D, E, F = m
            nt = (a*A + b*D, a*B + b*E, a*C + b*F + c, dd*A + e*D, dd*B + e*E, dd*C + e*F + f)
            parse(os.path.join(d, pend + '.mag'), nt, lay, depth + 1); pend = None
    return lay
def main():
    fn = sys.argv[1]; quiet = '--quiet' in sys.argv
    lay = parse(fn)
    def cells(names):
        S = set()
        for n in names:
            for (x1, y1, x2, y2) in lay.get(n, []):
                for x in range(x1, x2):
                    for y in range(y1, y2): S.add((x, y))
        return S
    poly = cells(['polysilicon', 'polycontact', 'ntransistor', 'ptransistor'])
    pcs = cells(['polycontact']); tr = cells(['ntransistor', 'ptransistor'])
    bad = []; info = []
    def err(m): bad.append(m)
    ys = sorted({y for _, y in poly}); y0, y1 = ys[0], ys[-1]
    def runs(y):
        r = []
        for x in sorted(x for (x, yy) in poly if yy == y):
            if r and r[-1][1] == x: r[-1][1] = x + 1
            else: r.append([x, x + 1])
        return r
    R = {y: runs(y) for y in range(y0, y1 + 1)}
    padsp = set()
    for y, r in R.items():
        for (a, b) in r:
            w = b - a
            if w > 6: err(f"P2 horizontal/wide poly w={w} y={y} x={a}")
            if w not in (2, 6) and w != 6:
                if w < 2 or w > 6: err(f"P1 poly width {w} y={y} x={a}")
            if w == 6 and not any((x, y + d) in pcs for x in range(a, b) for d in (0, -1, 1)) and not all((x, y) in pcs for x in range(a+1, b-1)):
                err(f"P1 wide poly without contact y={y} x={a}")
        for (a, b), (c, d) in zip(r, r[1:]):
            g = c - b
            if g == 8 or g > 16: continue
            if b - a > 2 or d - c > 2: padsp.add((g, y // 1)); continue
            err(f"P3 long-edge spacing {g} y={y} between x={a}..{b} and {c}..{d}")
    padg = sorted({g for g, _ in padsp})
    # pieces = connected components of poly
    def comps(S):
        S = set(S); out = []
        while S:
            st = [S.pop()]; c = set(st)
            while st:
                x, y = st.pop()
                for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                    if q in S: S.remove(q); c.add(q); st.append(q)
            out.append(c)
        return out
    pieces = comps(poly); ncols = 0; fn_pieces = 0
    cores = set()
    for P in pieces:
        xsP = [x for x, _ in P]; ysP = [y for _, y in P]
        # core x: most common run-left among 2-wide rows
        corex = {}
        for y in range(min(ysP), max(ysP) + 1):
            for (a, b) in R[y]:
                if all((x, y) in P for x in range(a, b)) and b - a == 2: corex[a] = corex.get(a, 0) + 1
        cx = max(corex, key=corex.get); cores.add(cx)
        if cx % 10: err(f"P6 poly core x={cx} off 10-lambda grid")
        func = any(q in tr for q in P)
        yl, yh = min(ysP), max(ysP) + 1
        if func:
            fn_pieces += 1
            for side, nx in (('L', cx - 10), ('R', cx + 10)):
                miss = [y for y in range(yl, yh) if not (((nx, y) in poly) and ((nx + 1, y) in poly))]
                # interruptions <=3 allowed: group consecutive
                grp = []
                for y in miss:
                    if grp and grp[-1][1] == y: grp[-1][1] = y + 1
                    else: grp.append([y, y + 1])
                for g in grp:
                    if g[1] - g[0] > 3: err(f"P4 piece x={cx} y={yl}..{yh}: no poly 8 away on {side} over y={g[0]}..{g[1]}")
        # P5
        pcy = sorted({y for (x, y) in P if (x, y) in pcs})
        L = (yh - yl) if not pcy else max(pcy[-1] + 1 - yl, yh - pcy[0])
        if L > 100: err(f"P5 poly piece x={cx} length/extent {L} >100")
    # wells
    def bbox(S):
        xs = [x for x, _ in S]; yy = [y for _, y in S]; return min(xs), min(yy), max(xs) + 1, max(yy) + 1
    nw = cells(['nwell']); pw = cells(['pwell'])
    nd = cells(['ndiffusion', 'ntransistor', 'ndcontact']); pd = cells(['pdiffusion', 'ptransistor', 'pdcontact'])
    if not nd <= pw: err("W1 ndiff/NMOS not all inside pwell")
    if not pd <= nw: err("W1 pdiff/PMOS not all inside nwell")
    rails = {'nsubstratencontact': ('Vdd', cells(['metal1'])), 'psubstratepcontact': ('GND', cells(['metal1']))}
    wells = []
    for name, S, key in (('nwell', nw, 'nsubstratencontact'), ('pwell', pw, 'psubstratepcontact')):
        for c in comps(S):
            x1, y1_, x2, y2 = bbox(c); sq = len(c) / (min(x2 - x1, y2 - y1_) ** 2)
            taps = [t for t in lay.get(key, []) if (t[0], t[1]) in c]
            need = math.ceil(sq / 3)
            wells.append((name, (x1, y1_, x2, y2), round(sq, 2), need, len(taps)))
            if len(taps) < need: err(f"W2 {name} comp {x1,y1_,x2,y2}: squares {sq:.2f} need {need} taps {len(taps)}")
    m1 = cells(['metal1', 'nsubstratencontact', 'psubstratepcontact', 'ndcontact', 'pdcontact', 'polycontact'])
    for key in ('nsubstratencontact', 'psubstratepcontact'):
        for (a, b, c, d) in lay.get(key, []):
            if not all((x, y) in m1 for x in range(a, c) for y in range(b - 1, d + 1)): err(f"W3 tap {key} {a,b,c,d} not covered by (and overlapped by >=1 of) a rail m1")
    # tiling (only meaningful for a single leaf cell)
    pxs = sorted(cores)
    tile = ''
    if 'use' not in open(fn).read():
        mm = cells(['metal1']); Wc = max(x for x, _ in mm) + 1 - min(x for x, _ in mm)
        if Wc % 10: err(f"P6 width {Wc} not multiple of 10")
        gap = Wc - (max(x for x, _ in poly) + 1) + min(x for x, _ in poly)
        if not (gap == 8 or gap > 16): err(f"P6 abutment poly gap {gap}")
        tile = f"W={Wc} abut-gap={gap}"
    print(f"{os.path.basename(fn)}: poly cores={len(cores)} functional pieces={fn_pieces} {tile}")
    print("  wells:", wells)
    print("  pad-reduced spacings (contact pad protrusion, DRC-legal): values", padg, "rows", len(padsp))
    for b in bad[:40]: print("  FAIL", b)
    print("  SPECIAL RULES:", "PASS" if not bad else f"{len(bad)} FAIL")
    sys.exit(1 if bad else 0)
main()
