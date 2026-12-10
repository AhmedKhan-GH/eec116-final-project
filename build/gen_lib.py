#!/usr/bin/env python3
"""EEC116 final project, stage 1: standard-cell template + generators for inv, inv_pair, tg, tg_pair, nand2.
Course tech SCN6M_DEEP.09 (lambda = 0.09 um).  Geometry is written in lambda to a magic Tcl script.
Layer cheat-sheet (student's sketches): m1 = blue, poly = red, m2 = pink (horizontal tracks), pdiff = orange, ndiff = green.
Usage: python3 gen_lib.py            -> writes <cell>_gen.tcl for every cell (run run_checks.py to execute + verify)
"""
import sys, os

TECH = "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
# ---------------- template constants (lambda) ----------------
H = 99                     # row height
RAIL = 8                   # Vdd/GND rail width (m1)
GND_Y = (0, 8)             # GND rail y range
VDD_Y = (H - 8, H)         # Vdd rail y range (91..99)
YND, NMW = 11, 4           # ndiff y=11..15, W=4
PY, PMW = 82, 6            # pdiff y=82..88, W=6
POLY_Y = (8, 91)           # full-height poly (gate overhang 3 beyond both diffusions)
K = 5                      # m2 signal tracks
TRK = [27 + 9 * i for i in range(K)]   # track i occupies y=TRK[i]..TRK[i]+5 (pitch 9, spacing 4)
NW_Y = (49, H + 3)         # nwell y range ; pwell is y=-5..49 (boundary at mid-cell: pwell 54, nwell 53)
PITCH = 10                 # poly pitch (gap 8)
# Row compaction: the geometry above is drawn on the original 99-lambda grid; DEL lists rows (pure vertical extrusions in
# every cell) that are removed on output, taking the slack out of the channel margins.
import os as _os
DEL = [int(v) for v in _os.environ.get('DEL', '17,18,19,77,78,79').split(',') if v]
def fy(y): return y - sum(1 for d in DEL if d < y)
H0 = H; H = fy(H0)

class Cell:
    def __init__(s, name, W):
        s.name, s.W = name, W
        s.r, s.lab = [], []
        s.tr = {}            # net -> [row, xmin, xmax]  (m2 track)
        s.pins = {}          # net -> (side, row)
        s.xs = []            # taps
    def R(s, lay, x1, y1, x2, y2): s.r.append((lay, x1, y1, x2, y2))
    # ---- poly ----
    def dummy(s, x): s.R('poly', x, POLY_Y[0], x + 2, POLY_Y[1])
    def gate(s, x, y1, y2): s.R('poly', x, y1, x + 2, y2)
    def pad(s, x, row, stub_to=None):
        """symmetric poly-contact pad on the gate column x (poly x..x+2) at track row 'row'; optional m1 stub to x-range stub_to=(x1,x2)"""
        y = TRK[row]
        s.R('poly', x - 2, y, x + 4, y + 6); s.R('pc', x - 1, y + 1, x + 3, y + 5)
        if stub_to: s.R('m1', min(stub_to[0], x - 1), y + 1, max(stub_to[1], x + 3), y + 5)
    def opad(s, x, y, side):
        """poly contact on gate column x (poly x..x+2) pushed entirely to one side ('L'/'R'); pc at y..y+4"""
        if side == 'L': s.R('poly', x - 4, y - 1, x + 2, y + 5); s.R('pc', x - 3, y, x + 1, y + 4)
        else:           s.R('poly', x, y - 1, x + 6, y + 5);     s.R('pc', x + 1, y, x + 5, y + 4)
    # ---- diffusion + contacts ----
    def ndiff(s, x1, x2): s.R('ndiff', x1, YND, x2, YND + NMW)
    def pdiff(s, x1, x2): s.R('pdiff', x1, PY, x2, PY + PMW)
    def gnd(s, cx): s.R('ndc', cx, 11, cx + 4, 15); s.R('m1', cx, 8, cx + 4, 15)
    def vdd(s, cx): s.R('pdc', cx, 84, cx + 4, 88); s.R('m1', cx, 84, cx + 4, 91)
    def ncon(s, cx): s.R('ndc', cx, 11, cx + 4, 15); s.R('m1', cx, 11, cx + 4, 15)
    def pcon(s, cx): s.R('pdc', cx, 82, cx + 4, 86); s.R('m1', cx, 82, cx + 4, 86)
    def vert(s, x1, x2, y1, y2): s.R('m1', x1, y1, x2, y2)
    # ---- m2 tracks ----
    def via(s, net, x1, row):
        """m1/m2 via pad 5x5 at x1..x1+5 on track row; registers the m2 track span"""
        y = TRK[row]
        s.R('m1', x1, y, x1 + 5, y + 5); s.R('m2c', x1, y, x1 + 5, y + 5)
        s.vlog = getattr(s, 'vlog', []); s.vlog.append((net, x1, row))
        t = s.tr.setdefault(net, [row, x1, x1 + 5])
        assert t[0] == row, (net, t, row)
        t[1], t[2] = min(t[1], x1), max(t[2], x1 + 5)
    def m1row(s, x1, x2, row):   # horizontal m1 strip on a track row (4 tall)
        y = TRK[row]; s.R('m1', x1, y + 1, x2, y + 5)
    def pin(s, net, side):
        """extend the m2 track of net to the left (x=0) or right (x=W) cell edge and label it"""
        row = s.tr[net][0]
        if side in ('L', 'LR'): s.tr[net][1] = 0
        if side in ('R', 'LR'): s.tr[net][2] = s.W
        if side in ('T', 'B', 'TR'):                 # vertical metal2 pin to the top / bottom edge (T/B: leftmost via, TR: rightmost)
            x = s.tr[net][2] - 5 if side == 'TR' else s.tr[net][1]
            s.R('m2', x, TRK[row], x + 5, H0) if side in ('T', 'TR') else s.R('m2', x, 0, x + 5, TRK[row] + 5)
            s.vx = getattr(s, 'vx', {}); s.vx[net] = x
        s.pins[net] = (side, row)
    def finish(s, taps):
        W = s.W
        for net, (row, x1, x2) in s.tr.items():
            s.R('m2', x1, TRK[row], x2, TRK[row] + 5)
        s.R('m1', 0, GND_Y[0], W, GND_Y[1]); s.R('m1', 0, VDD_Y[0], W, VDD_Y[1])
        for x in taps:
            s.R('psc', x, 2, x + 4, 6); s.R('nsc', x, 93, x + 4, 97)
        s.xs = list(taps)
        s.R('nwell', -6, NW_Y[0], W + 6, NW_Y[1]); s.R('pwell', -6, -5, W + 6, NW_Y[0])
        for net, (side, row) in s.pins.items():
            if side in ('T', 'B', 'TR'): s.lab.append((net, s.vx[net] + 2, 1 if side == 'B' else H0 - 1, 'm2'))
            else: s.lab.append((net, 1 if side in ('L', 'LR') else W - 1, TRK[row] + 2, 'm2'))
        s.lab.append(('GND', 1, 4, 'm1')); s.lab.append(('Vdd', 1, 95, 'm1'))
    def tcl(s):
        o = [f'tech load "{TECH}"', 'snap lambda', f'load {s.name}']
        for (l, x1, y1, x2, y2) in s.r:
            if fy(y2) > fy(y1): o.append(f'box {x1} {fy(y1)} {x2} {fy(y2)}; paint {l}')
        for (n, x, y, l) in s.lab: o.append(f'box {x} {fy(y)} {x} {fy(y)}; label {n} c {l}')
        o += ['box 0 0 0 0', f'save {s.name}']
        return "\n".join(o) + "\n"

def taps_for(W):
    t = [3, W - 7]
    if W >= 60: t.insert(1, (W // 2) - 2)
    return t

# ---------------- cells ----------------
def inv(rA=2, rY=3):
    c = Cell('inv', 30)
    c.dummy(0); c.dummy(20); c.gate(10, *POLY_Y)
    c.ndiff(3, 19); c.pdiff(3, 19)
    c.gnd(4); c.vdd(4)
    c.pad(10, rA, stub_to=(3, 13)); c.via('A', 3, rA); c.pin('A', 'L')
    c.ncon(14); c.pcon(14); c.vert(16, 19, 11, 86)        # Y vertical hugging the right dummy
    c.via('Y', 15, rY); c.pin('Y', 'R')
    c.finish(taps_for(30)); return c

def inv_pair(rA=0, rB=1, rAb=2, rBb=3):
    c = Cell('inv_pair', 40)
    c.dummy(0); c.dummy(30); c.gate(10, *POLY_Y); c.gate(20, *POLY_Y)
    c.ndiff(3, 29); c.pdiff(3, 29)
    c.ncon(4); c.pcon(4); c.vert(3, 6, 11, 86)               # Abar vertical (left, hugging dummy 0)
    c.gnd(14); c.vdd(14)                                      # shared source
    c.ncon(24); c.pcon(24); c.vert(26, 29, 11, 86)           # Bbar vertical (right)
    c.pad(10, rA, stub_to=(14, 19)); c.via('A', 14, rA); c.pin('A', 'L')
    c.pad(20, rB, stub_to=(14, 19)); c.via('B', 14, rB); c.pin('B', 'L')
    c.via('Abar', 4, rAb); c.pin('Abar', 'R')
    c.via('Bbar', 25, rBb); c.pin('Bbar', 'R')
    c.finish(taps_for(40)); return c

def nand2(rA=0, rB=1, rY=2):
    c = Cell('nand2', 40)
    c.dummy(0); c.dummy(30); c.gate(10, *POLY_Y); c.gate(20, *POLY_Y)
    c.ndiff(3, 29); c.pdiff(3, 29)
    c.gnd(4)                                                  # N source (left)
    c.ncon(24); c.pcon(24); c.vert(26, 29, 11, 86)           # Y vertical (N out + P out right)
    c.pcon(4); c.vert(3, 6, 72, 86); c.R('m1', 3, 72, 29, 76)   # P out (left) joined to Y by m1 lane above the channel
    c.vdd(14)
    c.pad(10, rA, stub_to=(3, 13)); c.via('A', 3, rA); c.pin('A', 'L')
    c.pad(20, rB, stub_to=(14, 23)); c.via('B', 14, rB); c.pin('B', 'L')
    c.via('Y', 25, rY); c.pin('Y', 'R')
    c.finish(taps_for(40)); return c

def nor4(name='nor4', mirror=False):
    c = Cell(name, 60)
    c.dummy(0); c.dummy(50)
    for x in (10, 20, 30, 40): c.gate(x, *POLY_Y)
    c.ndiff(3, 49); c.pdiff(3, 49)
    c.gnd(14); c.gnd(34)                                      # NMOS sources (parallel pull-down)
    c.ncon(4); c.ncon(24); c.ncon(44)                         # NMOS drains = Y
    c.vert(4, 8, 11, 24); c.vert(24, 28, 11, 24)              # drain risers to the Y strap
    c.R('m1', 4, 21, 49, 24)                                  # Y strap below the tracks (joins the three NMOS drains)
    c.vdd(4); c.pcon(44)                                      # PMOS series chain: Vdd at left, Y at right
    c.vert(46, 49, 11, 86)                                    # Y vertical hugging the right dummy
    c.pad(10, 0, stub_to=(3, 13)); c.via('A', 3, 0); c.pin('A', 'L')
    c.pad(20, 1, stub_to=(14, 23)); c.via('B', 14, 1); c.pin('B', 'L')
    c.pad(30, 2, stub_to=(24, 33)); c.via('C', 24, 2); c.pin('C', 'L')
    c.pad(40, 3, stub_to=(34, 43)); c.via('D', 34, 3); c.pin('D', 'L')
    c.via('Y', 45, 4); c.pin('Y', 'R')
    if mirror:                         # reflect about the poly grid (x -> 52 - x keeps poly on the 10-lambda grid)
        c.r = [(l, 52 - x2, y1, 52 - x1, y2) for (l, x1, y1, x2, y2) in c.r]
        c.tr = {n: [row, 52 - x2, 52 - x1] for n, (row, x1, x2) in c.tr.items()}
        c.pins = {n: ('L' if sd == 'R' else 'R', row) for n, (sd, row) in c.pins.items()}
        for n, (sd, row) in c.pins.items():
            if sd == 'L': c.tr[n][1] = 0
            else: c.tr[n][2] = c.W
    c.finish(taps_for(60)); return c

def nor4r(): return nor4('nor4r', mirror=True)     # NOR4 with inputs on the east edge and Y on the west edge


import json
def routed(name, W, jsonfile, gates, pins, diff_x2):
    """build a tg / tg_pair cell from the maze-router result (route_tg.py).  gates: {col x: (Nnet, Pnet)}"""
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), jsonfile)))
    c = Cell(name, W)
    for x in range(0, W, 10):
        if x not in gates: c.dummy(x)
    for xc, (nn, pn) in gates.items():
        h = d['pads'][str(xc)]; hn, hp = h['N'], h['P']
        c.gate(xc, POLY_Y[0], hn + 6)                       # NMOS piece
        c.gate(xc, hn + 9, POLY_Y[1])                       # PMOS piece (cut gap exactly 3)
        for hh in (hn, hp):
            c.R('poly', xc - 2, hh, xc + 4, hh + 6); c.R('pc', xc - 1, hh + 1, xc + 3, hh + 5)
    c.ndiff(3, diff_x2); c.pdiff(3, diff_x2)
    for net, x, y in (('c', 0, 0),):
        pass
    for x in d['contacts_x']:
        c.ncon(x); c.pcon(x)
    for net, shs in d['shapes'].items():
        cells = set()
        for (a, b, c2, e) in shs:
            for x in range(a, c2):
                for y in range(b, e): cells.add((x, y))
        R2 = (-2, -1, 0, 1, 2)                               # morphological closing with a 5x5 element: closes notches/necks narrower than the 3-lambda rules
        dil = {(x + a, y + b) for (x, y) in cells for a in R2 for b in R2}
        cells = {(x, y) for (x, y) in dil if all((x + a, y + b) in dil for a in R2 for b in R2)}
        for (x, y) in sorted(cells): c.R('m1', x, y, x + 1, y + 1)
    for (a, b, c2, e) in d.get('fix', []): c.R('m1', a, b, c2, e)      # neck/notch fillers found by fix_route.py (DRC-driven)
    for net, px, py in d['vias']:
        c.via(net, px, d['rows'][net])
    for n, side in pins.items(): c.pin(n, side)
    c.finish(taps_for(W))
    for (l, a, b, c2, e) in c.r:                              # guard: no m2 track may overlap a poly contact (magic would form a stacked pm12contact)
        if l == 'm2':
            for (l2, a2, b2, c3, e2) in c.r:
                assert not (l2 == 'pc' and a < c3 and c2 > a2 and b < e2 and e > b2), ('m2 over pc', (a, b, c2, e), (a2, b2, c3, e2))
    return c

def tg():
    """single TG, standard form: one poly column cut into the NMOS gate (S, lower) and the PMOS gate (Sbar, upper);
    A | gate | Y on shared-x diffusion.  A is a straight riser on the left; Y's contacts tab right along the diffusion
    rows to a straight riser in the free lane between the edge dummies, which leaves the gap next to the gate for the two
    gate contacts.  Tracks: S T2, A and Y T3, Sbar T4."""
    c = Cell('tg', 40)
    for x in (0, 20, 30): c.dummy(x)
    c.gate(10, POLY_Y[0], TRK[1] + 6); c.gate(10, TRK[1] + 9, POLY_Y[1])      # NMOS gate S | 3-lambda cut | PMOS gate Sbar
    c.ndiff(3, 19); c.pdiff(3, 19)
    c.ncon(4); c.pcon(4); c.vert(3, 6, 11, 86); c.via('A', 3, 2)            # A
    c.ncon(14); c.pcon(14)
    c.R('m1', 14, 11, 29, 15); c.R('m1', 14, 82, 29, 86); c.vert(26, 29, 11, 86); c.via('Y', 25, 2)   # Y
    c.pad(10, 1, stub_to=(9, 18)); c.via('S', 13, 1)
    c.pad(10, 3, stub_to=(9, 18)); c.via('Sbar', 13, 3)
    c.pin('A', 'L'); c.pin('Y', 'R'); c.pin('S', 'L'); c.pin('Sbar', 'L')
    c.finish(taps_for(40)); return c

def tg_pair():
    """combo TG (2:1 mux core), straight metal, top-down data flow.  Columns 20 (Sbar) and 30 (S) are full height and
    each carries one NMOS and one PMOS, so no poly cut is needed:
      ndiff 13..39: D0(14) | Sbar | Y(24) | S | D1(34)     pdiff 13..39: D1(14) | Sbar | Y(24) | S | D0(34)
    Y is one straight riser.  D0 and D1 each have a straight riser on each side; the two that would pass a gate pad are
    tabbed along the diffusion row into the free lanes between the edge dummies (x 3..7 and 43..47).
    Tracks: Y T1 (exits bottom), S T2 and Sbar T3 (full width), D1 T4 and D0 T5 (enter from the top)."""
    c = Cell('tg_pair', 60)
    for x in (0, 10, 40, 50): c.dummy(x)
    c.gate(20, *POLY_Y); c.gate(30, *POLY_Y)
    c.ndiff(13, 39); c.pdiff(13, 39)
    for x in (14, 24, 34): c.ncon(x); c.pcon(x)
    c.vert(24, 28, 11, 86); c.via('Y', 23, 0)                         # Y
    c.opad(30, TRK[1] - 4, 'R'); c.via('S', 31, 1)                    # S pad right of column 30, under its via
    c.opad(20, TRK[2] - 4, 'L'); c.via('Sbar', 16, 2)                 # Sbar pad left of column 20, under its via
    c.vert(14, 18, TRK[3], 86); c.via('D1', 14, 3)                    # D1, PMOS contact, straight down
    c.R('m1', 34, 11, 47, 15); c.vert(43, 47, 11, TRK[3] + 5); c.via('D1', 43, 3)   # D1, NMOS contact, tab right then up
    c.vert(34, 38, TRK[4], 86); c.via('D0', 33, 4)                    # D0, PMOS contact, straight down
    c.R('m1', 3, 11, 18, 15); c.vert(3, 7, 11, TRK[4] + 5); c.via('D0', 3, 4)       # D0, NMOS contact, tab left then up
    c.pin('Y', 'B'); c.pin('S', 'LR'); c.pin('Sbar', 'LR'); c.pin('D0', 'T'); c.pin('D1', 'TR')
    c.finish(taps_for(60)); return c

def drv_comp():
    """mux select driver, inv_pair footprint with double-width devices: SEL -> Sbar (gate 10), Sbar -> S (gate 20).
    NMOS 8 lambda (ndiff grows up toward T1), PMOS 12 lambda (pdiff grows down into the unused T4/T5 margin); drawn on the
    99-grid: ndiff 11..22 and pdiff 73..88 lose the deleted rows -> 8 and 12 after compaction.  One contact per column.
    Pins: SEL T1 (west); S T2, Sbar T3 (east, matching tg2v)."""
    c = Cell('drv_comp', 40)
    c.dummy(0); c.dummy(30); c.gate(10, *POLY_Y); c.gate(20, *POLY_Y)
    c.R('ndiff', 3, 11, 29, 22); c.R('pdiff', 3, 73, 29, 88)
    c.ncon(4); c.pcon(4); c.vert(3, 6, 11, 86)                # Sbar drain riser (left)
    c.gnd(14); c.vdd(14)                                      # shared source
    c.ncon(24); c.pcon(24); c.vert(26, 29, 11, 86)           # S drain riser (right)
    c.pad(10, 0, stub_to=(14, 19)); c.via('SEL', 14, 0); c.pin('SEL', 'L')
    c.pad(20, 2, stub_to=(14, 19)); c.via('Sbar', 14, 2)     # stage-2 input on the Sbar track
    c.via('Sbar', 4, 2); c.pin('Sbar', 'R')
    c.via('S', 25, 1); c.pin('S', 'R')
    c.finish(taps_for(40)); return c

def inv_wide(name='inv_wide', nt=30, pb=73, rY=1):
    """2-finger inverter in the inv_pair footprint for large devices: both gates take A (one shared pad pair on T3, the only
    track row clear of the tall diffusion), both drains are Y.  Diffusion runs under the m2 tracks: ndiff 11..nt,
    pdiff pb..88 on the 99-grid (rows 17-19 / 77-79 are removed by compaction).  W per finger = (nt-11-3) / (88-pb-3);
    total W = 2x.  Defaults nt=30, pb=73 -> N 2x16 = 32, P 2x12 = 24."""
    c = Cell(name, 40)
    c.dummy(0); c.dummy(30); c.gate(10, *POLY_Y); c.gate(20, *POLY_Y)
    c.R('ndiff', 3, 11, 29, nt); c.R('pdiff', 3, pb, 29, 88)
    c.ncon(4); c.pcon(4); c.vert(3, 6, 11, 86)               # drain riser (left)
    c.gnd(14); c.vdd(14)                                      # shared source
    c.ncon(24); c.pcon(24); c.vert(26, 29, 11, 86)           # drain riser (right)
    c.pad(10, 2, stub_to=(14, 19)); c.pad(20, 2, stub_to=(14, 19)); c.via('A', 14, 2); c.pin('A', 'L')
    c.via('Y', 4, rY); c.via('Y', 25, rY); c.pin('Y', 'R')
    c.finish(taps_for(40)); return c

def drv_clk():
    """clock driver: stage 1 = single-finger inverter P12/N6 (spec's 12/6), stage 2 = 3-finger inverter P3x18/N3x9 = 54/27.
    Stage 1 is the inv footprint with taller diffusion (x 0..30); stage 2 sits at x 30..80: gates 40/50/60 tied by a
    poly bar on T2, drains (Y) at 34/54, sources at 44/64.  A on T1 (west), n1 (stage 1 -> 2) on T2, Y on T3 (east)."""
    c = Cell('drv_clk', 80)
    # stage 1
    c.dummy(0); c.dummy(20); c.gate(10, *POLY_Y)
    c.R('ndiff', 3, 11, 19, 18); c.R('pdiff', 3, 73, 19, 88)          # N 6, P 12 after compaction
    c.gnd(4); c.vdd(4)
    c.pad(10, 1, stub_to=(3, 13)); c.via('A', 3, 1); c.pin('A', 'L')
    c.ncon(14); c.pcon(14); c.vert(16, 19, 11, 86)
    c.via('n1', 15, 2)
    # stage 2
    c.dummy(30); c.dummy(70)
    for g in (40, 50, 60): c.gate(g, *POLY_Y)
    c.R('ndiff', 33, 11, 69, 23); c.R('pdiff', 33, 67, 69, 88)        # N 9, P 18 per finger
    c.ncon(34); c.pcon(34); c.vert(33, 36, 11, 86)                    # drain (left)
    c.gnd(44); c.vdd(44)                                               # source
    c.ncon(54); c.pcon(54)                                             # drain (middle): split riser, bridged on m2
    c.vert(56, 59, 11, TRK[1] + 5); c.vert(56, 59, TRK[3], 86)
    c.gnd(64); c.vdd(64)                                               # source
    for g in (40, 50, 60): c.pad(g, 2)                                 # gate pads on T2, tied by m1
    c.R('m1', 39, TRK[2] + 1, 63, TRK[2] + 5)
    c.via('Ym', 55, 1); c.R('m2', 55, TRK[1], 60, TRK[3] + 5)
    c.via('n1', 44, 2)
    c.via('Y', 34, 3); c.via('Y', 55, 3); c.pin('Y', 'R')
    del c.tr['Ym']
    c.finish(taps_for(80)); return c

CELLS = {'inv': inv, 'inv_pair': inv_pair, 'tg_pair': tg_pair, 'nand2': nand2, 'nor4': nor4, 'drv_comp': drv_comp, 'drv_clk': drv_clk}

if __name__ == '__main__':
    for n, f in CELLS.items():
        c = f(); open(f'{n}_gen.tcl', 'w').write(c.tcl() + 'quit -noprompt\n'); print(n, c.W, H)
