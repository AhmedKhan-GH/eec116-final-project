"""Two-row bit-slice blocks at the 170-lambda bit pitch: full adder (fa) and safest DFF (dff).
Each row is a flat cell built from library cells placed side by side; the cells' own m2 tracks are dropped and re-drawn
per net (one m2 segment per net per track).  Nets that change track or leave the row use vertical metal3 columns.
Row 1 sits on top (normal), row 2 below it flipped, sharing the GND rail.  Inputs enter the top edge and outputs
leave the bottom edge on metal3."""
import sys, itertools, shutil
sys.argv = ['x', 'inv']
exec(open('run_checks.py').read().split('\nresults = {}')[0])
T, H0, fy = G.TRK, G.H0, G.fy
P = 170

def part(fn, kw, x0, nets):
    c = fn(**kw); out = []
    for (l, a, b, cc, d) in c.r:
        if l != 'm2': out.append((l, a + x0, b, cc + x0, d))
    vias = [(nets[n], x + x0, r) for (n, x, r) in getattr(c, 'vlog', [])]
    return out, vias

def row(name, parts, cols, W=P, vcols=(), lpins=(), rpins=()):
    """parts: (gen, kwargs, x0, netmap); cols: (net, x, [tap rows], ext) ext subset of 'lo'/'hi' (local y=0 / y=H0)"""
    if os.path.exists(name + '.mag'): os.remove(name + '.mag')          # magic 'load' would paint over a stale copy
    c = G.Cell(name, W); segs = {}
    for fn, kw, x0, nets in parts:
        r, v = part(fn, kw, x0, nets); c.r += r
        for (n, x, rr) in v: segs.setdefault((n, rr), []).append((x, x + 5))
    for (n, x, taps, ext) in cols:
        for rr in taps:
            segs.setdefault((n, rr), []).append((x, x + 5)); c.R('m3c', x, T[rr], x + 5, T[rr] + 5)
        ys = [T[rr] for rr in taps] + [T[rr] + 5 for rr in taps] + ([0] if 'lo' in ext else []) + ([H0] if 'hi' in ext else [])
        c.R('m3', x, min(ys), x + 5, max(ys))
    for (n, rr) in lpins: segs.setdefault((n, rr), []).append((0, 5))           # pin on the left edge, on its track
    for (n, rr) in rpins: segs.setdefault((n, rr), []).append((W - 5, W))       # pin on the right edge
    for (n, x, rr) in vcols:                                                    # m2 drop from track rr to the GND edge
        segs.setdefault((n, rr), []).append((x, x + 5)); c.R('m2', x, 0, x + 5, T[rr] + 5)
    spans = {}
    for (n, rr), xs in segs.items():
        a, b = min(p[0] for p in xs), max(p[1] for p in xs); spans[(n, rr)] = (a, b); c.R('m2', a, T[rr], b, T[rr] + 5)
    for (n1, r1), (a1, b1) in spans.items():                       # same-track segments of different nets must be >= 4 apart
        for (n2, r2), (a2, b2) in spans.items():
            if r1 == r2 and n1 < n2: assert b1 + 4 <= a2 or b2 + 4 <= a1, (name, r1, n1, n2, (a1, b1), (a2, b2))
    for (n, x, rr) in vcols:                                                    # a drop must clear every other net on the tracks it crosses
        for (n2, r2), (a2, b2) in spans.items():
            if n2 != n and r2 < rr: assert x + 5 + 4 <= a2 or b2 + 4 <= x, (name, 'drop', n, 'hits', n2, r2, (a2, b2))
    for (n1, x1, _), (n2, x2, _) in itertools.combinations(vcols, 2): assert abs(x1 - x2) >= 9, (name, n1, n2)
    xs = sorted((x, n) for (n, x, _, _) in cols)
    for (x1, n1), (x2, n2) in zip(xs, xs[1:]): assert x2 - x1 >= 9, (name, n1, n2)
    c.R('m1', 0, G.GND_Y[0], W, G.GND_Y[1]); c.R('m1', 0, G.VDD_Y[0], W, G.VDD_Y[1])
    open(name + '_gen.tcl', 'w').write(c.tcl() + 'quit -noprompt\n'); magic(open(name + '_gen.tcl').read(), name + '_gen')
    return spans

def block(name, r1, r2, pins_top, pins_bot, pins_left=(), pins_right=()):
    if os.path.exists(name + '.mag'): os.remove(name + '.mag')
    write_use_file(name + '_h', [(r1, 'r1', (1, 0, 0, 0, 1, H), (0, 0, P, H)), (r2, 'r2', (1, 0, 0, 0, -1, H), (0, 0, P, H))])
    lab = ''.join(f'box {x+2} {2*H-1} {x+2} {2*H-1}\nlabel {n} c m3\n' for n, x in pins_top)
    lab += ''.join(f'box {x+2} 1 {x+2} 1\nlabel {n} c m3\n' for n, x in pins_bot)
    for n, rw, rr in pins_left:
        y = H + T[rr] - 3 + 2 if rw == 1 else H - (T[rr] - 3) - 2
        lab += f'box 1 {y} 1 {y}\nlabel {n} c m2\n'
    for n, rw, rr in pins_right:
        y = H + T[rr] - 3 + 2 if rw == 1 else H - (T[rr] - 3) - 2
        lab += f'box {P-1} {y} {P-1} {y}\nlabel {n} c m2\n'
    lab += f'box 1 {H+4} 1 {H+4}\nlabel GND c m1\nbox 1 {2*H-4} 1 {2*H-4}\nlabel Vdd c m1\nbox 1 4 1 4\nlabel Vdd c m1\n'
    magic(HEAD + f'load {name}_h\nselect top cell\nflatten {name}\nload {name}\nbox -10 -10 {P+10} {2*H+10}\nerase labels\n' + lab
          + f'save {name}\nquit -noprompt\n', name + '_gen')
    n, why = drc_count(magic(drc_script(name), name + '_drc')); print(name, 'DRC', n, why[:400])
    write_use_file(name + '_pair', [(name, 'a0', (1, 0, 0, 0, 1, 0), (0, 0, P, 2*H)), (name, 'a1', (1, 0, P, 0, 1, 0), (0, 0, P, 2*H))])
    n2, why2 = drc_count(magic(drc_script(name + '_pair'), name + '_pair_drc')); print(name, 'DRC pair', n2, why2[:400])
    print(name, 'special', special(name + '.mag')[0], special(name + '_pair.mag')[0])
    magic(HEAD + f'load {name}\nextract all\next2sim labels on\next2sim\nquit -noprompt\n', name + '_ext')
    dev = parse_sim(name + '.sim'); print(name, 'devices', len(dev), sorted(set((t, L, w) for t, g, s, d, L, w in dev)))

# ---------------- full adder ----------------
# No metal3, pins on the cell edges as in the hand drawing: A, B enter the left edge of row 1, Cin enters and Sum leaves the
# left edge of row 2.  Cout leaves the RIGHT edge of row 2 on T4, the same track as Cin on the left edge, so abutting bit
# slices ripple the carry with no wiring (no metal1/metal2-only routing exists at 170 with Cout on the left).
# P, Pbar and nAB drop from row 1 to row 2 on vertical metal2 over the shared GND rail.
# row 1: inv_pair (A,B) | tg_pair XOR1 (S=A: D0=B, D1=Bbar -> P) | nand2 (A,B) -> nAB | inv P -> Pbar
#   tracks: T0 P | T1 A, nAB | T2 Abar, Pbar | T3 Bbar | T4 B
_=row('fa_r1', [
    (G.inv_pair, dict(rA=1, rB=4, rAb=2, rBb=3), 0, dict(A='A', B='B', Abar='Abar', Bbar='Bbar')),
    (G.tg_pair, {}, 40, dict(Y='P', S='A', Sbar='Abar', D0='B', D1='Bbar')),
    (G.nand2, dict(rA=1, rB=4, rY=1), 100, dict(A='A', B='B', Y='nAB')),
    (G.inv, dict(rA=0, rY=2), 140, dict(A='P', Y='Pbar'))],
    [], vcols=[('P', 32, 0), ('nAB', 152, 1), ('Pbar', 161, 2)], lpins=[('A', 1), ('B', 4)])
# row 2 (flipped): tg_pair XOR2 (S=P: D0=Cin, D1=Cbar -> Sum) | inv Cin -> Cbar (after the TG) | nand2 (P,Cin) -> nPC | nand2 (nAB,nPC) -> Cout
#   tracks: T0 Sum, nAB | T1 P, nPC | T2 Pbar | T3 Cbar | T4 Cin, Cout
_=row('fa_r2', [
    (G.tg_pair, {}, 0, dict(Y='Sum', S='P', Sbar='Pbar', D0='Cin', D1='Cbar')),
    (G.inv, dict(rA=4, rY=3), 60, dict(A='Cin', Y='Cbar')),
    (G.nand2, dict(rA=1, rB=4, rY=1), 90, dict(A='P', B='Cin', Y='nPC')),
    (G.nand2, dict(rA=0, rB=1, rY=4), 130, dict(A='nAB', B='nPC', Y='Cout'))],
    [], vcols=[('P', 32, 1), ('nAB', 152, 0), ('Pbar', 161, 2)], lpins=[('Sum', 0), ('Cin', 4)], rpins=[('Cout', 4)])
_=block('fa', 'fa_r1', 'fa_r2', [], [], pins_left=[('A', 1, 1), ('B', 1, 4), ('Sum', 2, 0), ('Cin', 2, 4)], pins_right=[('Cout', 2, 4)])

# ---------------- safest DFF ----------------
# Every inverter minimum (4/6).  The phib->ph and isolation inverters are 30-wide inv cells in 40-wide slots, leaving a
# 10-lambda gap that the cells' own wells (6 past each edge) and the row's rails bridge.
# No metal3 (as in the hand drawing): CLK and D enter on metal2 at the left edge of the master row, Q and Qbar leave at
# the left edge of the slave row; phib, ph and J1 drop to the slave row on vertical metal2 over the shared GND rail, each
# at an x where the tracks it crosses are free.
# row 1 (master): inv CLK->phib | inv phib->ph | tg_pair (S=ph: D0=D at clk low, D1=Fm at clk high) -> M | inv_pair (M->J1, J1->Fm)
# tracks: T0 CLK, M | T1 ph, J1 | T2 phib | T3 Fm | T4 D
_=row('dff_r1', [
    (G.inv, dict(rA=0, rY=2), 0, dict(A='CLK', Y='phib')),
    (G.inv, dict(rA=2, rY=1), 40, dict(A='phib', Y='ph')),
    (G.tg_pair, {}, 70, dict(Y='M', S='ph', Sbar='phib', D0='D', D1='Fm')),
    (G.inv_pair, dict(rA=0, rB=1, rAb=1, rBb=3), 130, dict(A='M', B='J1', Abar='J1', Bbar='Fm'))],
    [], vcols=[('phib', 15, 2), ('ph', 34, 1), ('J1', 160, 1)], lpins=[('CLK', 0), ('D', 4)])
# row 2 (slave, flipped), in the drawing's order: inv X->Q | inv_pair (Sn->X, X->Fs) | tg_pair (S=ph: D1=J2 at clk high,
# D0=Fs at clk low) -> Sn | inv isolation J1->J2.   tracks: T0 Sn | T1 ph | T2 phib, J1 | T3 X, J2 | T4 Q, Fs
_=row('dff_r2', [
    (G.inv, dict(rA=3, rY=4), 0, dict(A='X', Y='Q')),
    (G.inv_pair, dict(rA=0, rB=3, rAb=3, rBb=4), 30, dict(A='Sn', B='X', Abar='X', Bbar='Fs')),
    (G.tg_pair, {}, 70, dict(Y='Sn', S='ph', Sbar='phib', D0='Fs', D1='J2')),
    (G.inv, dict(rA=2, rY=3), 140, dict(A='J1', Y='J2'))],
    [], vcols=[('phib', 15, 2), ('ph', 34, 1), ('J1', 160, 2)], lpins=[('Q', 4), ('X', 3)])
_=block('dff', 'dff_r1', 'dff_r2', [], [], pins_left=[('CLK', 1, 0), ('D', 1, 4), ('Q', 2, 4), ('Qb', 2, 3)])

# ---------------- irsim ----------------
vecs = [dict(A=a, B=b, Cin=c) for a, b, c in itertools.product((0, 1), repeat=3)]
ok, res, out = run_table('fa', ['A', 'B', 'Cin', 'Sum', 'Cout'], vecs,
                         lambda v: {'Sum': v['A'] ^ v['B'] ^ v['Cin'], 'Cout': int(v['A'] + v['B'] + v['Cin'] >= 2)})
print('fa irsim', sum(r[3] for r in res), '/', len(res), [r for r in res if not r[3]][:3])
# DFF: positive edge.  Each step: set D with CLK low, then raise CLK; check Q after the edge, then change D while CLK high (must hold)
seq = [1, 0, 0, 1, 1, 0, 1, 0, 1, 1, 0, 0]
cmd = ['stepsize 100', 'h Vdd', 'l GND', 'l CLK', 'l D', 's', 'h CLK', 's', 'l CLK', 's']
exp = []
for d in seq:
    cmd += ['l CLK', 's', drive('D', d), 's', 'd D CLK Q Qb']; exp.append(None)          # clk falls, then D changes (clk low): Q holds old
    cmd += ['h CLK', 's', 'd D CLK Q Qb']; exp.append(d)                                 # rising edge: Q = D
    cmd += [drive('D', 1 - d), 's', 'd D CLK Q Qb']; exp.append(d)                       # D changes while clk high: Q holds
rows = read_d(irsim('dff', cmd)); good = 0; prevq = 0; bad = []
for e, r in zip(exp, rows):
    want = prevq if e is None else e
    if r.get('Q') == str(want) and r.get('Qb') == str(1 - want): good += 1
    else: bad.append((e, r))
    if e is not None: prevq = e
print('dff irsim', good, '/', len(exp), len(rows), bad[:3])
for n in ('fa', 'dff'): shutil.copy(n + '.mag', f'../cells/{n}.mag')
