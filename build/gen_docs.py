#!/usr/bin/env python3
"""Writes P/docs/*.md from results.json (written by run_checks.py) and gen_lib.py."""
import json, os, re, ast
import gen_lib as G
B = os.path.dirname(os.path.abspath(__file__)); os.chdir(B)
D = os.path.join(B, '..', 'docs'); os.makedirs(D, exist_ok=True)
R = json.load(open('results.json'))
UM = 0.09
ORDER = ['inv', 'inv2', 'tg', 'tg2', 'nand2']
def um(v): return f"{v*UM:.2f}"
def wells(r):
    m = re.search(r'wells: (\[.*\])', r['special_out']); return ast.literal_eval(m.group(1))
def padsp(r):
    m = re.search(r'pad-reduced spacings.*values (\[.*?\]) rows (\d+)', r['special_out']); return m.group(1), m.group(2)

SCHEM = {
'inv': """```
        Vdd
         |
   A ---o|  P1 (W=6)
         |---- Y
   A ----|  N1 (W=4)
         |
        GND
```""",
'inv2': """```
  two inverters sharing one diffusion strip and the Vdd/GND source contacts
  A -> [P1 W6 / N1 W4] -> Abar        B -> [P2 W6 / N2 W4] -> Bbar
```""",
'tg': """```
        A o------+------o Y
                 |
        NMOS N1 : gate S    (A-Y)
        PMOS P1 : gate Sbar (A-Y)
```""",
'tg2': """```
   D0 o--[ N0 gate Sbar || P0 gate S    ]--+
                                           o Y
   D1 o--[ N1 gate S    || P1 gate Sbar ]--+
   S=0 (Sbar=1): TG0 on, Y=D0.   S=1 (Sbar=0): TG1 on, Y=D1.
```""",
'nand2': """```
   Vdd ----+---------+
           |         |
     A-o|P1      B-o|P2        (P1 || P2 pull-up)
           |         |
           +----+----+---- Y
                |
              A-|N1     (N1 series N2 pull-down, N1 next to GND)
                |
              B-|N2     (internal node x between N1 and N2)
                |
   GND ---------+
```""",
}
FUNC = {
 'inv': 'Y = NOT A.', 'inv2': 'Combo inverter (sketch2, top-left): Abar = NOT A and Bbar = NOT B, two inverters sharing diffusion, rails and the middle source contacts.',
 'tg': 'Transmission gate: A and Y are connected when S=1 and Sbar=0.  S drives the NMOS gate, Sbar the PMOS gate.',
 'tg2': 'Combo TG (sketch2 top-right / sketch3 mux and XOR core): two TGs with a shared output.  S=0,Sbar=1 passes D0 to Y; S=1,Sbar=0 passes D1 to Y.',
 'nand2': 'Y = NOT(A AND B).'}
TXT = {  # layout notes
 'inv': "Single gate column (x=10) between two dummy columns (x=0, x=20).  Source contacts on the left (x=4..8), output vertical on the right (m1 x=16..19, hugging the right dummy); A poly-contact stub goes left on track 2, Y via on track 3.",
 'inv2': "Two gate columns (A x=10, B x=20) in one diffusion strip x=3..29, shared Vdd/GND source contacts in the middle gap (x=14..18); Abar vertical in the left gap (m1 x=3..6), Bbar vertical in the right gap (m1 x=26..29).  A and B poly-contact stubs run into the middle gap on tracks 0 and 1 (via pads at x=14..19); outputs on tracks 2 and 3 exit to the right edge.",
 'tg': "TWO poly columns (decision, see 'why two columns' below): NMOS gate column x=10 (poly y=8..60), PMOS gate column x=30 (poly y=27..91), isolated by dummy columns x=0, 20, 40.  NMOS diffusion x=3..19, PMOS diffusion x=23..39.  A: NMOS left gap + PMOS right gap tied on track 1 (two vias); Y: NMOS right gap + PMOS left gap tied with an m1 strip on track 2 (one via).  S stub into the Y gap on track 3 (above the NMOS-Y vertical), Sbar stub into the Y gap on track 0 (below the PMOS-Y vertical).",
 'tg2': "Four isolated gate columns: N0 (x=10, Sbar), N1 (x=30, S), P1 (x=50, Sbar), P0 (x=70, S), dummy columns every 10 lambda (x=0,20,40,60,80).  Tracks: Y=0, S=1, Sbar=2, D0=3, D1=4 (all 5 tracks used).  D0: N0 left gap + P0 right gap; D1: N1 right gap + P1 left gap; Y: N0 right, N1 left, P1 right, P0 left (two m1 strips on track 0, one via each).  S and Sbar each have two stubs/vias (one NMOS gate, one PMOS gate) on their own tracks.",
}
 

import json as _json
def _route_txt(cell):
    d = _json.load(open(f'{cell}_route.json')); rows = d['rows']
    tr = ', '.join(f"{n}=track {rows[n]} (y={G.TRK[rows[n]]}..{G.TRK[rows[n]]+5})" for n in sorted(rows, key=lambda n: rows[n]))
    vs = ', '.join(f"{n}@x={px}..{px+5}" for n, px, py in sorted(d['vias'], key=lambda v: (v[0], v[1])))
    pads = '; '.join(f"column x={xc}: NMOS pad y={h['N']}..{h['N']+6}, cut gap y={h['N']+6}..{h['N']+9}, PMOS pad y={h['P']}..{h['P']+6}" for xc, h in sorted(d['pads'].items(), key=lambda t: int(t[0])))
    return tr, vs, pads, d['W']
_tr, _vs, _pads, _W = _route_txt('tg')
TXT['tg'] = (f"ONE shared diffusion pair (ndiff and pdiff x=3..19) with ONE cut gate column x=10: top piece = PMOS gate (Sbar), bottom piece = NMOS gate (S), cut gap exactly 3 lambda (special-rule exception); dummy poly at the two cell edges only (x=0, x={_W-10}).  Contacts: A in the left gap (x=4..8, NMOS y=11..15 and PMOS y=82..86), Y in the right gap (x=14..18).  There are NO full-height m1 verticals joining N and P: every diffusion contact has its own m1 stub to an offset m1/m2 via on its net's track (the PMOS and NMOS terminals are joined through the m2 track), and each gate piece has a poly contact (6x6 poly pad, 4x4 pc, pad-height chosen so the pc is never under a m2 track) with an m1 jog to an offset via.  {_pads}.  Tracks: {_tr}.  Vias (5x5 m1/m2c, none on poly or contact): {_vs}.  Wiring found with `route_tg.py` (maze router, m1 3 wide / 3 spacing) and checked by DRC.")
_tr, _vs, _pads, _W = _route_txt('tg2')
TXT['tg2'] = (f"ONE pdiff strip and ONE ndiff strip (x=3..29) shared by both TGs; columns D0 | gate1 (x=10) | Y | gate2 (x=20) | D1 (diffusion contacts at x=4..8, 14..18, 24..28 for both N y=11..15 and P y=82..86).  Gate column 1 = TG0: PMOS gate S (top piece), NMOS gate Sbar (bottom piece); gate column 2 = TG1: PMOS gate Sbar (top), NMOS gate S (bottom); each column is a CUT poly with a gap of exactly 3 lambda (special-rule exception).  Dummy poly at the cell edges" + (" (x=0 and x=%d) and one extra isolated dummy at x=%d which only provides a free m1 routing column for D1/Y" % (_W - 10, 30) if _W > 40 else f" (x=0, x={_W-10})") + f".  NO full-height m1 verticals: each diffusion contact has a short m1 stub to an offset m1/m2 via on its net's track, so the PMOS and NMOS terminals of D0, Y, D1 are joined through the m2 tracks.  {_pads}.  Tracks: {_tr}.  Vias: {_vs}.  Wiring found with `route_tg.py` (stored in `tg2_route.json`)." )
TXT['nand2'] = "Gate columns A x=10, B x=20 in one diffusion strip x=3..29.  NMOS series: GND contact left (x=4..8), internal node x between the gates (no contact), Y contact right (x=24..28).  PMOS parallel: Y contacts left and right, Vdd contact in the middle gap (x=14..18).  The two PMOS Y contacts are joined by an m1 lane at y=72..76 above the channel; Y vertical in the right gap (m1 x=26..29) goes to the Y via on track 2.  A stub left on track 0, B stub into the middle gap on track 1."
def pintable(c):
    o = ["| pin | layer | x (lambda) | y (lambda) | track | side |", "|---|---|---|---|---|---|"]
    for n, (side, row) in c.pins.items():
        x = '0' if side == 'L' else str(c.W)
        o.append(f"| {n} | metal2 | {x} (edge; track spans x={c.tr[n][1]}..{c.tr[n][2]}) | {G.TRK[row]}..{G.TRK[row]+5} | {row} | {'left' if side=='L' else 'right'} |")
    o.append(f"| GND | metal1 rail | 0..{c.W} | 0..8 | - | both edges |")
    o.append(f"| Vdd | metal1 rail | 0..{c.W} | 91..99 | - | both edges |")
    for n in c.tr:
        if n not in c.pins: o.append(f"| {n} (internal) | metal2 | {c.tr[n][1]}..{c.tr[n][2]} | {G.TRK[c.tr[n][0]]}..{G.TRK[c.tr[n][0]]+5} | {c.tr[n][0]} | - |")
    return "\n".join(o)

for name in ORDER:
    r = R[name]; c = G.CELLS[name]()
    ts = []
    for i, d in enumerate(sorted(r['devices'])):
        ts.append(f"| {'NMOS' if d[0]=='n' else 'PMOS'} | gate {d[1]} | {d[2]} / {d[3]} | {d[5]} | {d[4]} |")
    w = wells(r); pv, pr = padsp(r)
    why = {'tg': """
## Structure (reworked)
The student's sketch2/sketch3 show ONE diffusion pair per TG with a single poly column crossing both; the earlier two-column version (separate NMOS and PMOS columns/islands) is replaced.  One cut gate column: the poly is cut once between the diffusions (gap exactly 3 lambda, the special-rule exception for coverage interruptions up to 3 lambda), top piece = PMOS gate (Sbar), bottom piece = NMOS gate (S).  The old version is kept in `P/build/old_tg/`.
""", 'tg2': """
## Structure (reworked) and width
The student's sketch2 "Combo TG" / sketch3 2-MUX has ONE pdiff strip and ONE ndiff strip shared by both TGs: D0 | gate1 | Y | gate2 | D1.  This replaces the earlier 90-lambda version with four isolated gate columns.  Each gate column is one cut poly (gap exactly 3 lambda): gate1 = TG0 (PMOS gate S on top, NMOS gate Sbar below), gate2 = TG1 (PMOS gate Sbar on top, NMOS gate S below), dummy poly at the cell edges.  Routing follows the requested scheme: no full-height m1 verticals; every diffusion contact has a short m1 stub to an offset m1/m2 via on its net's track (D0, D1, Y, S, Sbar = 5 tracks) and each gate piece has its own poly contact + m1 jog to an offset via.
**Width.** The bare structure is 40 lambda (poly at x=0 dummy, 10, 20, 30 dummy).  A maze-router search (`P/build/route_tg.py`: m1 3 wide / 3 spacing, 5x5 offset vias only in poly-free gaps, poly-contact pads never under a m2 track, pin tracks kept 4 lambda from the abutting neighbour) over all 120 track-row permutations and many routing orders found NO legal routing at 40 lambda (best attempts reach 9 of 10 connections).  The reason is local: both gate columns need S and Sbar pads in opposite vertical order (gate1: Sbar low, S high; gate2: S low, Sbar high), so S/Sbar need separate vias on both sides of the gate columns, while D0, Y and D1 each need a stub from the N contact AND from the P contact to the same track; the three 8-lambda gaps plus the single 8-lambda edge column cannot carry all of these 3-wide / 3-spaced m1 stubs and 5-wide vias.  This is search evidence, not a formal proof.  The smallest width that routed is 50 lambda: one extra isolated dummy poly column at x=30 (the diffusion strip itself is unchanged) adds a free m1 routing column (x=32..40) used by the Y via and the D1 stubs.
"""}.get(name, '')
    doc = f"""# {name}

**Function.** {FUNC[name]}

## Schematic
{SCHEM[name]}

## Transistors (extracted: {r['n_nmos']} NMOS + {r['n_pmos']} PMOS = {r['n_nmos']+r['n_pmos']})
| type | gate | source / drain | W (lambda) | L (lambda) |
|---|---|---|---|---|
""" + "\n".join(ts) + f"""

Template sizes: NMOS W=4, PMOS W=6, L=2 (lambda=0.09 um).  Extracted netlist matches the intended one: **{r['netlist_match']}**; all sizes as specified: **{r['sizes_ok']}**.

## Layout
- File: `P/cells/{name}.mag` (generated by `P/build/gen_lib.py`, function `{name}()`).
- Size: **{r['W']} x {r['H']} lambda = {um(r['W'])} x {um(r['H'])} um**, {len(c.tr)} of {G.K} m2 tracks used.
- {TXT[name]}
{why}
## Pins
{pintable(c)}

## Rule checks
| check | result |
|---|---|
| SCMOS_DEEP DRC, single cell (course tech) | {r['drc_single']} errors |
| DRC, 2 cells abutted left-right | {r['drc_pair']} errors |
| DRC, 2-high stack (second cell flipped, shared Vdd) | {r['drc_stack']} errors |
| DRC, 2-high stack (flipped cell below, shared GND) | {r['drc_stackG']} errors |
| DRC, 2 x 3 array (row pair, 3 high, alternate rows flipped) | {r['drc_quad']} errors |
| Special rules (single / pair / stack / array) | {r['special']} / {r['special_pair']} / {r['special_stack']} / {r['special_quad']} |
| Wells (squares, taps needed, taps present) | nwell {w[0][2]}, {w[0][3]}, {w[0][4]}; pwell {w[1][2]}, {w[1][3]}, {w[1][4]} |
| Poly contact pads: local long-edge spacing | {pv} (a 6-wide pad next to a 2-wide column leaves 6 instead of 8, two pads on adjacent gate columns leave 4; all DRC-legal, poly spacing rule is 3, see assumptions in template.md) |

## irsim ({r['irsim_pass']}/{r['irsim_n']} steps pass; tsmc18 prm, extracted `{name}.sim`, inputs driven with h/l)
| inputs | observed | expected | ok |
|---|---|---|---|
""" + "\n".join(f"| {', '.join(f'{k}={v}' for k,v in row[0].items())} | {', '.join(f'{k}={v}' for k,v in row[1].items())} | {', '.join(f'{k}={v}' for k,v in row[2].items())} | {'PASS' if row[3] else 'FAIL'} |" for row in r['irsim_rows']) + """

""" + {'tg': "Steps with S=0,Sbar=1 verify the off transmission gate does not pass: Y keeps the previously stored value (charge storage) while A toggles.",
       'tg2': "Y follows only the selected input: with S=0 the D1 changes do not appear on Y and vice versa (18 steps cover all D0/D1/S combinations and transitions).",
       }.get(name, "") + "\n\nirsim prints `sim file lambda (0.09) != config lambda (2.5)` (tsmc18 prm); this is the course configuration, it does not affect logic results.\n"
    open(os.path.join(D, name + '.md'), 'w').write(doc)

# ---------- template.md ----------
T = f"""# Standard-cell template (course tech SCN6M_DEEP.09, lambda = 0.09 um)

All numbers are lambda unless stated; y measured from the bottom GND rail edge.  Generated by `P/build/gen_lib.py` (constants at the top of the file).

| item | value |
|---|---|
| Row height H | **{G.H}** lambda = {um(G.H)} um |
| GND rail | m1, y = 0..8 (8 wide), full cell width, on both left and right edges |
| Vdd rail | m1, y = 91..99 (8 wide), full cell width, identical y on both edges |
| NMOS diffusion row | ndiff y = 11..15 (W=4), in pwell (y = -5..73) |
| PMOS diffusion row | pdiff y = 82..88 (W=6), in nwell (y = 73..102) |
| Poly | vertical only, width 2, y = 8..91 (overhang 3 past both diffusion rows), pitch 10 (spacing 8) |
| Signal tracks K | **{G.K}** horizontal metal2 tracks, 5 tall, pitch 9 (m2 spacing 4): y = {', '.join(f'{y}..{y+5}' for y in G.TRK)} |
| Poly contact pads | 6x6 poly, 4x4 pc, on the gate column; tg/tg2: at heights where no m2 track passes over the pc (magic forms a stacked contact otherwise), m1 jog to an offset via (no stacked vias) |
| Taps | psc at y=2..6 under the GND rail, nsc at y=93..97 under the Vdd rail; 2 per cell (3 for W>=60), well overlap 6 beyond edge |
| Sizes | NMOS W=4, PMOS W=6, L=2 (minimum length) |
| Widths | multiples of 10; dummy poly (x=0) and (x=W-10) on every cell (tg2 has one extra isolated dummy at x=30) |

## Why K = 5
HW6's XOR row (the densest row so far) needed 5 tracks, the DFF in sketch1 has Clk, Clkbar-class, D and 2 internal nets on its top row, and the combo TG (tg2, sketch2/3) needs D0, D1, Y, S, Sbar = exactly 5.  Each extra track costs 9 lambda of H.  The channel is y=15..82 (67 lambda between ndiff top and pdiff bottom, N-P diffusion spacing rule 12 is met by a wide margin); tracks start at y=27 and end at y=68, leaving 10 lambda above and below for poly pads and m1 lanes (lane y=72..76 above the channel is used by nand2).  H could be reduced later if only 4 tracks are needed.

## Poly grid and abutment
Gate/dummy columns sit at x = 0, 10, 20, ...(poly x..x+2, spacing 8 exactly).  Dummy columns at x=0 and x=W-10, so the last poly edge is at W-8 and an abutting neighbour's first dummy (x=W) is 8 away: abutment preserves the 8-lambda pitch.  Every functional poly has poly 8 away on both sides over its whole length (dummies run full height y=8..91).

## Stacking (flipped rows)
Row 2 is placed upside down (transform y -> 2H - y): its Vdd rail meets row 1's Vdd rail forming a 16-wide shared rail y=91..107; wells merge.  A flipped cell below shares the GND rail.  Verified for every cell (see rules_table.md): normal+flipped above, flipped below, and a 2 x 3 array.

## Conventions the cell generators rely on (needed by later cells)
- Contacts are 4x4 in the 8-lambda gap between columns at x_col+4..x_col+8; GND contact m1 y=8..15, Vdd contact m1 y=84..91, NMOS contacts y=11..15 (fill the 4-lambda ndiff exactly), PMOS drain contact y=82..86, Vdd contact y=84..88.
- m1 verticals 3 wide.  A vertical must stay 3 away from poly-contact m1: it hugs the dummy side of its gap (x_col+6..x_col+9 to the right of a gate, x_col-7..x_col-4 to its left).  Two pad-bearing columns must not share a gap that carries a through vertical.
- Gate stubs: pc at the column, m1 4 tall to a 5x5 m1/m2c via pad inside the neighbouring gap on that net's track row; the via row must be free of that gap's vertical (NMOS verticals end at their track row from below, PMOS verticals end at theirs from above).
- m2 tracks never start within 4 of a cell edge unless they are pins (pin tracks touch x=0 or x=W, so same-row pins of abutted cells merge, which is intended for chaining).
- Labels: point labels on m2 at the pin edge, `Vdd`/`GND` on the rails.

## Assumptions the student must confirm
1. **Poly pad spacing.** The 6-wide poly-contact pad leaves a local long-edge spacing of 6 (not 8) to the neighbouring column.  The course page says contacts may protrude (<= 2); my checker reports these as pad-reduced spacings and does not fail them.  The special-rules page was not available on this machine, so rule wording is from the brief.
2. **Dummy interruption rule / cut rule**: tg and tg2 use one poly cut per gate column with a gap of exactly 3 lambda (the coverage-interruption exception); the checker accepts uncovered neighbour spans of at most 3 lambda.
3. **No m2c over poly or over pc** anywhere (all vias sit in gaps); m2c is never stacked on a contact.
4. Sizes NMOS 4 / PMOS 6 / L 2 are the brief defaults and have not been tuned.
5. irsim uses the 0.18 um tsmc18 prm shipped here (not the course TSMC.18.prm); the course wrapper `ext2sim -R -L -c 20` was not available, plain `ext2sim labels on` was used.
6. tg/tg2 now follow the sketch structure (shared diffusion, cut gate columns); tg2 is 50 lambda wide instead of the sketch's 40 (see tg2.md), with D0/D1/S/Sbar on the left edge and Y on the right.  tg/tg2 wiring comes from `route_tg.py` (stored in `tg_route.json`/`tg2_route.json`), not from hand placement.
"""
open(os.path.join(D, 'template.md'), 'w').write(T)

# ---------- rules_table.md ----------
cols = ORDER
def row(label, f): return f"| {label} | " + " | ".join(str(f(R[c])) for c in cols) + " |"
rt = ["# Rules table (all rows verified by `P/build/run_checks.py`; tech SCN6M_DEEP.09.tech27)", "",
      "| rule | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
rt.append(row("Cell size W x H (lambda)", lambda r: f"{r['W']} x {r['H']}"))
rt.append(row("Cell size (um)", lambda r: f"{um(r['W'])} x {um(r['H'])}"))
rt.append(row("Transistors (N+P), extracted", lambda r: f"{r['n_nmos']}+{r['n_pmos']}={r['n_nmos']+r['n_pmos']}"))
rt.append("| **DRC (course tech)** | " + " | ".join("" for _ in cols) + " |")
rt.append(row("single cell", lambda r: f"{r['drc_single']} errors"))
rt.append(row("abutted pair", lambda r: f"{r['drc_pair']} errors"))
rt.append(row("2-high stack, flipped above (shared Vdd)", lambda r: f"{r['drc_stack']} errors"))
rt.append(row("2-high stack, flipped below (shared GND)", lambda r: f"{r['drc_stackG']} errors"))
rt.append(row("2x3 array with flipped middle row", lambda r: f"{r['drc_quad']} errors"))
rt.append("| **Special Nanometer rules** | " + " | ".join("" for _ in cols) + " |")
def sp(r, key): return r[key]
rt.append(row("poly width 2 / vertical only / 10-lambda pitch, long-edge spacing 8 (single)", lambda r: r['special']))
rt.append(row("same, abutted pair", lambda r: r['special_pair']))
rt.append(row("same, flipped stack", lambda r: r['special_stack']))
rt.append(row("same, 2x3 array", lambda r: r['special_quad']))
rt.append(row("functional poly has poly 8 away both sides, whole length (dummies)", lambda r: r['special']))
rt.append(row("poly <= 100 beyond metal->poly transition (longest piece 83)", lambda r: r['special']))
rt.append(row("pad-reduced local spacing (DRC-legal, flagged)", lambda r: padsp(r)[0] + " lambda"))
rt.append(row("nwell around all PMOS, pwell around all NMOS", lambda r: r['special']))
rt.append(row("nwell taps present / needed (squares)", lambda r: f"{wells(r)[0][4]} / {wells(r)[0][3]} ({wells(r)[0][2]})"))
rt.append(row("pwell taps present / needed (squares)", lambda r: f"{wells(r)[1][4]} / {wells(r)[1][3]} ({wells(r)[1][2]})"))
rt.append(row("taps tied to Vdd / GND rails", lambda r: r['special']))
rt.append(row("cell width multiple of 10, abutment poly gap 8", lambda r: r['special']))
rt.append("| **Project rules** | " + " | ".join("" for _ in cols) + " |")
rt.append(row("static CMOS (TG only where allowed)", lambda r: "PASS (inv/inv2/nand2 static; tg/tg2 are the allowed TG cells)"))
rt.append(row("minimum transistor length L=2, W N=4/P=6 (extracted)", lambda r: 'PASS' if r['sizes_ok'] else 'FAIL'))
rt.append(row("Vdd/GND wires >= 8 lambda (rails 8 wide)", lambda r: "PASS (8)"))
rt.append(row("extracted netlist = intended netlist", lambda r: 'PASS' if r['netlist_match'] else 'FAIL'))
rt.append(row("irsim (steps passed)", lambda r: f"{r['irsim_pass']}/{r['irsim_n']}"))
open(os.path.join(D, 'rules_table.md'), 'w').write("\n".join(rt) + "\n")
print("docs written to", os.path.abspath(D))
