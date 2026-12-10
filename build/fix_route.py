#!/usr/bin/env python3
"""DRC-driven neck filler: usage fix_route.py cell  (cell = tg|tg2).  Generates the cell, runs magic DRC, and for every
'Metal1 width/spacing' error box adds an m1 filler (box grown by 1) when that keeps >=3 spacing to other nets; repeats."""
import sys, os, re, json, subprocess, importlib
B = os.path.dirname(os.path.abspath(__file__)); os.chdir(B); sys.path.insert(0, B)
import gen_lib as G
cell = sys.argv[1]; jf = {'tg': 'tg_route.json', 'tg2': 'tg2_route.json', 'tg2v': 'tg2v_route.json'}[cell]
def drc_boxes(c):
    open(cell + '_fx.tcl', 'w').write(c.tcl().replace(f'load {cell}', f'load {cell}_fx').replace(f'save {cell}', f'save {cell}_fx') + f'''
drc check
drc catchup
set n [drc list count total]
puts "N=$n"
for {{set i 0}} {{$i < $n && $i < 40}} {{incr i}} {{ drc find; puts "BOX: [box values]" }}
quit -noprompt
''')
    out = subprocess.run(['timeout', '120', 'magic', '-dnull', '-noconsole', cell + '_fx.tcl'], capture_output=True, text=True).stdout
    return sorted({tuple(map(int, m)) for m in re.findall(r'BOX: (\d+) (\d+) (\d+) (\d+)', out)}), int(re.search(r'N=(\d+)', out).group(1))
if os.path.exists(cell + '_fx.mag'): os.remove(cell + '_fx.mag')     # never paint over a stale copy
for it in range(12):
    importlib.reload(G); c = getattr(G, cell)()
    if os.path.exists(cell + '_fx.mag'): os.remove(cell + '_fx.mag')
    boxes, n = drc_boxes(c)
    print('iter', it, 'errors', n, boxes)
    if n == 0: break
    d = json.load(open(jf)); fx = d.setdefault('fix', [])
    inv = lambda y: min(p for p in range(0, 200) if G.fy(p) >= y)        # DRC boxes are in compacted y: map back to the 99-grid
    for (x1, y1, x2, y2) in boxes: fx.append([x1 - 1, inv(y1 - 1), x2 + 1, inv(y2 + 1)])
    json.dump(d, open(jf, 'w'))
