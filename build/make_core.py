"""core.mag: floorplan placement of the verified blocks + metal3..6 wiring.
Rows (bottom->top): Acc reg 0 | Max reg 186 | AND row 372 (flipped) | Mux row 465 | Adder 558 | Subtractor 744 | Input reg 930.
Control column x 1360: clock driver (0, flipped), Zero reg 186, NOR8 (x 1340, AND row), drivers (mux row), FA bit 8 744, Clear reg 930.
Per bit column x0 = 170 b, metal3 verticals at x0 + {3 inb, 23 sum, 33 in_r, 43 max, 52 acc, 61 acc_c, 73 max_c, 139 mux}."""
exec(open('make_blocks.py').read().split('# ---------------- full adder ----------------')[0])
NB, P = 8, 170
H = G.H                                   # 93
W = NB * P + 170                          # 1530
CX = NB * P                               # 1360 control column
Y_ACC, Y_MAX, Y_AND, Y_MUX, Y_ADD, Y_SUB, Y_IN = 0, 186, 372, 465, 558, 744, 930
ty = lambda r: G.fy(T[r])                 # compacted track bottom (24, 33, 42, 51, 60)
def mux_y(r): return Y_MUX + ty(r)                    # normal row
def and_y(r): return Y_AND + H - ty(r) - 5           # flipped row: track r occupies [and_y, and_y+5]

# ---------- variant blocks with metal3 landing vias stacked on the pin vias ----------
PADS = {'dff': {'CLK': (3, 117), 'Qb': (3, 37), 'Q': (15, 28), 'D': (73, 153)},
        'fa': {'A': (14, 126), 'B': (14, 153), 'Sum': (23, 64)}}
VAR = {'dff_a': ('dff', ['CLK', 'Q', 'D']), 'dff_b': ('dff', ['CLK', 'Q', 'Qb', 'D']),
       'fa_s': ('fa', ['A', 'B']), 'fa_a': ('fa', ['A', 'B', 'Sum'])}
for v, (base, pins) in VAR.items():
    if os.path.exists(v + '.mag'): os.remove(v + '.mag')
    s = HEAD + f'load {base}\nselect top cell\nflatten {v}\nload {v}\n'
    s += 'box 0 3 3 6\nerase labels\n'           # one Vdd label per block (the rails join at core level)
    for p in pins:
        x, y = PADS[base][p]; s += f'box {x} {y} {x+5} {y+5}\npaint m3c\n'
    magic(s + f'save {v}\nquit -noprompt\n', v + '_gen')
def pad(base, pin, x0, y0):
    x, y = PADS[base][pin]; return x0 + x, y0 + y

# ---------- mux row (normal) and AND row (flipped) ----------
# mux = inv_pair | tg_pair | inv : the input inverters keep the pass gates from driving back onto max / in_r,
# the output inverter restores polarity.  S / Sbar run edge to edge on T1 / T2 so the cells abut into one row.
CN, MUXC, DRVC = 'core', 'mux2', 'drivers'
MW = 130                                   # mux cell = inv_pair 40 + tg_pair 60 + inv 30; the core bridges the 40 to the bit pitch
# inv_pair | tg_pair | inv, metal2 only, west -> east: D1 (T0) and D0 (T3) enter on the west edge, Y (T4) leaves on the east
# edge, S / Sbar (T1 / T2) run edge to edge so the eight cells and the driver abut into one select bus.
row(MUXC, [(G.inv_pair, dict(rA=3, rB=0, rAb=4, rBb=3), 0, dict(A='D0', B='D1', Abar='d0b', Bbar='d1b')),
           (G.tg_pair, {}, 40, dict(Y='yb', S='S', Sbar='Sbar', D0='d0b', D1='d1b')),
           (G.inv, dict(rA=0, rY=4), 100, dict(A='yb', Y='Y'))],
    [], W=MW, lpins=[('D1', 0), ('D0', 3), ('S', 1), ('Sbar', 2)], rpins=[('Y', 4), ('S', 1), ('Sbar', 2)])
_ml = ''.join(f'box {x} {ty(r) + 2} {x} {ty(r) + 2}\nlabel {n} c m2\n' for n, x, r in
              [('D1', 1, 0), ('D0', 1, 3), ('S', 1, 1), ('Sbar', 1, 2), ('Y', MW - 1, 4)])
magic(HEAD + f'load {MUXC}\nbox 0 {ty(0)} 38 {ty(0) + 5}\npaint metal2\n' + _ml +     # D1 pin stretched to x 38
      f'box 1 4 1 4\nlabel GND c m1\nbox 1 {H - 4} 1 {H - 4}\nlabel Vdd c m1\nsave {MUXC}\nquit -noprompt\n', 'mux_lab')
parts = [(G.drv_comp, {}, 0, dict(SEL='sign', Sbar='Sbar', S='S')),
         (G.drv_comp, {}, 40, dict(SEL='clear_r', Sbar='clrb_m', S='cs1')),
         (G.drv_comp, {}, 80, dict(SEL='clear_r', Sbar='clrb_a', S='cs2'))]
cols = [('sign', 23, [0], ''), ('clrb_m', 65, [2], ''), ('clrb_a', 104, [2], '')]
DW = 120                                   # drivers = 3 x drv_comp; the core bridges the 50 to the core edge
row(DRVC, parts, cols, W=DW, lpins=[('S', 1), ('Sbar', 2)], rpins=[('clear_r', 0)])

parts, cols = [], []
WA = CX - 20                              # AND row cell ends where NOR8 begins
for b in range(NB):
    x0 = P * b
    parts += [(G.nand2, dict(rA=0, rB=2, rY=3), x0, dict(A=f'sum{b}', B='clrb_a', Y=f'na{b}')),
              (G.inv, dict(rA=3, rY=1), x0 + 40, dict(A=f'na{b}', Y=f'accc{b}')),
              (G.nand2, dict(rA=0, rB=4, rY=3), x0 + 70, dict(A=f'muxY{b}', B='clrb_m', Y=f'nm{b}')),
              (G.inv, dict(rA=3, rY=1), x0 + 110, dict(A=f'nm{b}', Y=f'maxc{b}'))]
    cols += [(f'sum{b}', x0 + 23, [0], ''), (f'accc{b}', x0 + 61, [1], ''), (f'maxc{b}', x0 + 73, [1], ''), (f'muxY{b}', x0 + 139, [0], '')]
cols += [('clrb_a', CX - 80, [2], ''), ('clrb_m', CX - 60, [4], '')]
row('core_and', parts, cols, W=WA)

# ---------- placement ----------
N_ = lambda x, y: (1, 0, x, 0, 1, y)
F_ = lambda x, y: (1, 0, x, 0, -1, y + H)
items = []
for b in range(NB):
    x0 = P * b
    items += [('dff_a', f'acc{b}_r', N_(x0, Y_ACC), (0, 0, P, 2*H)), ('dff_a', f'max{b}_r', N_(x0, Y_MAX), (0, 0, P, 2*H)),
              ('fa_a', f'add{b}', N_(x0, Y_ADD), (0, 0, P, 2*H)), ('fa_s', f'sub{b}', N_(x0, Y_SUB), (0, 0, P, 2*H)),
              ('dff_b', f'in{b}_r', N_(x0, Y_IN), (0, 0, P, 2*H))]
items += [(MUXC, f'mux{b}', N_(P * b, Y_MUX), (0, 0, MW, H)) for b in range(NB)]
items += [('core_and', 'androw', F_(0, Y_AND), (0, 0, WA, H)), (DRVC, 'drivers', N_(CX, Y_MUX), (0, 0, DW, H)),
          ('nor8', 'nor8', F_(CX - 20, Y_AND), (0, 0, 190, H)), ('dff_a', 'zero_r', N_(CX, Y_MAX), (0, 0, P, 2*H)),
          ('fa_a', 'sub8', N_(CX, Y_SUB), (0, 0, P, 2*H)), ('dff_a', 'clear_r', N_(CX, Y_IN), (0, 0, P, 2*H)),
          ('drv_clk', 'drv_clk', F_(CX, Y_ACC), (0, 0, 80, H))]
if os.path.exists(CN + '.mag'): os.remove(CN + '.mag')
write_use_file(CN, items)

# ---------- top-level wiring ----------
R = []                                    # (layer, x1, y1, x2, y2)
L = []                                    # (label, layer, x, y)
def r(l, x1, y1, x2, y2): R.append((l, min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))
def v3(x, y1, y2): r('m3', x, y1, x + 5, y2)                 # metal3 vertical, 5 wide
def h3(x1, x2, y): r('m3', x1, y, x2, y + 5)                 # metal3 horizontal, 5 tall
def jog4(px, py, cx):
    """pad m3c at (px,py) -> m3 stub up 13 -> m4c -> m4 to column cx -> m4c ; returns the column's top y"""
    r('m3', px, py, px + 5, py + 13); r('m4c', px, py + 8, px + 5, py + 13)
    r('m4', min(px, cx), py + 8, max(px, cx) + 5, py + 13); r('m4c', cx, py + 8, cx + 5, py + 13)
    return py + 13
NORIN = {0: 164, 1: 34, 2: 154, 3: 24, 4: 144, 5: 14, 6: 133, 7: 3}      # bit -> NOR8 input strip x (H D G C F B E A)
for b in range(NB):
    x0 = P * b
    # in_r: Q pad -> column 32 -> adder A (m3 jog), mux D1 (row landing), NOR8 bus (m4)
    qx, qy = pad('dff', 'Q', x0, Y_IN); h3(qx, x0 + 38, qy)
    ax, ay = pad('fa', 'A', x0, Y_ADD); h3(ax, x0 + 38, ay)
    yb = Y_AND + 9 + 9 * b                                    # NOR8 bus line
    v3(x0 + 33, yb, qy + 5); r('m4c', x0 + 33, yb, x0 + 38, yb + 5)
    sx = CX - 20 + NORIN[b]
    r('m4', x0 + 33, yb, sx + 5, yb + 5); r('m4c', sx, yb, sx + 5, yb + 5)
    r('m3c', sx, Y_AND + 2, sx + 5, Y_AND + 7); r('m3', sx, Y_AND + 2, sx + 5, yb + 5)
    # inb: Qb pad -> column 3 -> subtractor B (m3 jog)
    bx, by = pad('dff', 'Qb', x0, Y_IN); sbx, sby = pad('fa', 'A', x0, Y_SUB)        # subtractor A = in_r_b (gate input)
    v3(x0 + 3, sby, by + 5); h3(x0 + 3, sbx + 5, sby)
    # max: Q pad -> column 41 -> mux D0 (landing), subtractor A (m4 jog)
    mx, my = pad('dff', 'Q', x0, Y_MAX); h3(mx, x0 + 48, my)
    sax, say = pad('fa', 'B', x0, Y_SUB); top = jog4(sax, say, x0 + 43)              # subtractor B = max
    v3(x0 + 43, my, top); L.append((f'max{b}', 'm3', mx + 2, my + 2))
    # acc: Q pad -> column 50 -> adder B (m4 jog)
    cqx, cqy = pad('dff', 'Q', x0, Y_ACC); h3(cqx, x0 + 57, cqy)
    abx, aby = pad('fa', 'B', x0, Y_ADD); top = jog4(abx, aby, x0 + 52)
    v3(x0 + 52, cqy, top); L.append((f'acc{b}', 'm3', cqx + 2, cqy + 2))
    # sum: adder Sum pad -> column 23 -> acc AND A (AND row T0)
    smx, smy = pad('fa', 'Sum', x0, Y_ADD); v3(x0 + 23, and_y(0), smy + 5)
    # acc_c: acc AND Y (T1 col 59) -> acc reg D (m3 jog)
    dx, dy = pad('dff', 'D', x0, Y_ACC); v3(x0 + 61, dy, and_y(1) + 5); h3(x0 + 61, dx + 5, dy)
    # max_c: max AND Y (T1 col 73) -> max reg D
    dx, dy = pad('dff', 'D', x0, Y_MAX); v3(x0 + 73, dy, and_y(1) + 5)
    # mux Y (mux T0 col 82) -> max AND A (AND T0 col 82)
    v3(x0 + 139, and_y(0), mux_y(4) + 5)
    # bridge the 40 lambda between the 130-wide mux cell and the bit pitch: rails, wells, S / Sbar, and Y out to its landing
    gx = x0 + 130
    for y1, y2 in ((0, 8), (85, 93)): r('m1', gx, Y_MUX + y1, x0 + P, Y_MUX + y2)
    r('nwell', gx, Y_MUX + 46, x0 + P, Y_MUX + 96); r('pwell', gx, Y_MUX - 5, x0 + P, Y_MUX + 46)
    for rr in (1, 2): r('m2', gx, mux_y(rr), x0 + P, mux_y(rr) + 5)
    r('m2', gx, mux_y(4), x0 + 144, mux_y(4) + 5)
    # core-level landings on the mux pins (the cell itself is metal2 only)
    r('m3c', x0 + 33, mux_y(0), x0 + 38, mux_y(0) + 5)                                   # in_r -> D1 (T0)
    r('m3c', x0 + 139, mux_y(4), x0 + 144, mux_y(4) + 5)                                 # Y (T4) -> AND
    yj = Y_MUX + 66                                                                       # max -> D0 (T3) via a metal4 jog
    r('m4c', x0 + 43, yj, x0 + 48, yj + 5); r('m4', x0 + 4, yj, x0 + 48, yj + 5); r('m4c', x0 + 4, yj, x0 + 9, yj + 5)
    r('m3', x0 + 4, mux_y(3), x0 + 9, yj + 5); r('m3c', x0 + 4, mux_y(3), x0 + 9, mux_y(3) + 5)
    # input label
    dx, dy = pad('dff', 'D', x0, Y_IN); r('m3', dx, dy, dx + 5, dy + 5); L.append((f'in{b}', 'm3', dx + 2, dy + 2))

# control column
# drivers gap (CX+120 .. core edge): rails, wells, and clear_r from the drivers' east-edge pin to its metal3 landing
for y1, y2 in ((0, 8), (85, 93)): r('m1', CX + DW, Y_MUX + y1, CX + 170, Y_MUX + y2)
r('nwell', CX + DW, Y_MUX + 46, CX + 170, Y_MUX + 96); r('pwell', CX + DW, Y_MUX - 5, CX + 170, Y_MUX + 46)
r('m2', CX + DW, mux_y(0), CX + 135, mux_y(0) + 5); r('m3c', CX + 130, mux_y(0), CX + 135, mux_y(0) + 5)
cqx, cqy = pad('dff', 'Q', CX, Y_IN); h3(cqx, CX + 135, cqy); v3(CX + 130, mux_y(0), cqy + 5); L.append(('clear_r', 'm3', cqx + 2, cqy + 2))
dx, dy = pad('dff', 'D', CX, Y_IN); r('m3', dx, dy, dx + 5, dy + 5); L.append(('clear', 'm3', dx + 2, dy + 2))
sx, sy = pad('fa', 'Sum', CX, Y_SUB); v3(CX + 23, mux_y(0), sy + 5); L.append(('sign', 'm3', sx + 2, sy + 2))
# FA bit 8: A = 0 (GND rail of row 1 at y 837..845), B = 1 (Vdd rail at 922..930)
ax, ay = pad('fa', 'A', CX, Y_SUB); r('m3', ax, Y_SUB + 94, ax + 5, ay + 5)
r('m2', ax, Y_SUB + 94, ax + 5, Y_SUB + 99); r('m2c', ax, Y_SUB + 94, ax + 5, Y_SUB + 99); r('m3c', ax, Y_SUB + 94, ax + 5, Y_SUB + 99)
bx, by = pad('fa', 'B', CX, Y_SUB); r('m3', bx, by, bx + 5, Y_SUB + 183)
r('m2', bx, Y_SUB + 178, bx + 5, Y_SUB + 183); r('m2c', bx, Y_SUB + 178, bx + 5, Y_SUB + 183); r('m3c', bx, Y_SUB + 178, bx + 5, Y_SUB + 183)
# clear_r_b: driver outputs (mux row T2) -> m4 -> AND row buses (T2 clrb_a, T4 clrb_m)
v3(CX + 65, mux_y(2), 539); r('m4c', CX + 65, 534, CX + 70, 539); r('m4', CX - 60, 534, CX + 70, 539)
r('m4c', CX - 60, 534, CX - 55, 539); v3(CX - 60, and_y(4), 539); L.append(('clear_r_b', 'm3', CX + 67, mux_y(2) + 2))
v3(CX + 104, mux_y(2), 548); r('m4c', CX + 104, 543, CX + 109, 548); r('m4', CX - 80, 543, CX + 109, 548)
r('m4c', CX - 80, 543, CX - 75, 548); v3(CX - 80, and_y(2), 548)
# NOR8 Y (flipped strip x 115..120 at y 441..465) -> zero reg D
ny = Y_AND + H - 15; r('m3c', CX - 20 + 115, ny - 5, CX - 20 + 120, ny); dx, dy = pad('dff', 'D', CX, Y_MAX)
v3(CX - 20 + 115, dy, ny); h3(dx, CX - 20 + 120, dy)
zx, zy = pad('dff', 'Q', CX, Y_MAX); r('m3', zx, zy, zx + 5, zy + 5); L.append(('zero', 'm3', zx + 2, zy + 2))
# bit-0 carry-ins: subtractor Cin = Vdd (rail 736..752), adder Cin = GND (rail 643..659), on the left margin
for yc, ytie in ((Y_SUB + 28, Y_SUB), (Y_ADD + 28, Y_ADD + 93)):
    r('m2', -10, yc, 3, yc + 5); r('m2c', -10, yc, -5, yc + 5)
    r('m1', -10, min(yc, ytie - 8), -5, max(yc + 5, ytie + 8))
r('m1', -10, Y_SUB - 8, 0, Y_SUB + 8)
# clock: drv_clk (flipped at CX,0): A at y 55..60 (label clk), Y m2 at y 37..42 -> m5 spine
r('m2', CX, 55, CX + 3, 60); L.append(('clk', 'm2', CX + 1, 57))
SPX = W - 25
r('m2', CX + 60, 37, SPX - 5, 42); r('m3c', SPX - 10, 37, SPX - 5, 42); r('m3', SPX - 10, 37, SPX - 5, 52)
r('m4c', SPX - 10, 47, SPX - 5, 52); r('m4', SPX - 10, 46, SPX + 6, 52); r('m5c', SPX + 1, 46, SPX + 6, 51)
CLKROWS = [Y_ACC, Y_MAX, Y_IN]
r('m5', SPX, 46, SPX + 8, Y_IN + 143)
for y0 in CLKROWS:
    r('m6', 0, y0 + 135, W, y0 + 143); r('m6c', SPX, y0 + 135, SPX + 8, y0 + 143)
    for x0 in [P * b for b in range(NB)] + ([CX] if y0 in (Y_MAX, Y_IN) else []):
        cx, cy = pad('dff', 'CLK', x0, y0)
        r('m3', cx, cy, cx + 5, cy + 15); r('m4c', cx, cy + 10, cx + 5, cy + 15); r('m4', cx, cy + 9, cx + 16, cy + 15)
        r('m5c', cx + 10, cy + 9, cx + 15, cy + 14); r('m5', cx + 8, cy + 9, cx + 16, cy + 26); r('m6c', cx + 8, y0 + 135, cx + 16, y0 + 143)
# power: GND bands to a left metal2 strap, Vdd bands to a right metal2 strap
GNDB = [85, 271, 457, 643, 829, 1015]; VDDB = [0, 178, 364, 550, 736, 922, 1108]
for g in GNDB:
    r('m1', -30, g, 0, g + 16); r('m2c', -29, g + 5, -24, g + 10)
r('m2', -30, 85, -22, 1031)
for v in VDDB:
    h_ = 8 if v in (0, 1108) else 16
    r('m1', CX, v, W + 23, v + h_); r('m2c', W + 16, v + (h_ // 2) - 2, W + 21, v + (h_ // 2) + 3)
r('m2', W + 15, 0, W + 23, 1116)
L += [('GND', 'm1', -28, 90), ('Vdd', 'm1', W + 18, 4)]

LAY = {'m1': 'metal1', 'm2': 'metal2', 'm3': 'metal3', 'm4': 'metal4', 'm5': 'metal5', 'm6': 'metal6',
       'm2c': 'm2c', 'm3c': 'm3c', 'm4c': 'm4c', 'm5c': 'm5c', 'm6c': 'm6c'}
order = ['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm2c', 'm3c', 'm4c', 'm5c', 'm6c']
s = HEAD + f'load {CN}\n'
for l in order:
    for (ll, x1, y1, x2, y2) in R:
        if ll == l: s += f'box {x1} {y1} {x2} {y2}\npaint {LAY[l]}\n'
for (n, l, x, y) in L: s += f'box {x} {y} {x} {y}\nlabel {n} c {LAY[l]}\n'
magic(s + f'save {CN}\nquit -noprompt\n', CN + '_gen')
n, why = drc_count(magic(drc_script(CN), CN + '_drc')); print(CN, 'DRC', n)
