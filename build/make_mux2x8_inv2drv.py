"""8xMUX2 row, top-down data flow: select driver (2 x inv2 in parallel, each a two-stage buffer SEL -> Sbar -> S),
a 10-lambda filler where S drops from T4 to T2 on metal1, then 8 x tg2v (one per bit).  S (T2) and Sbar (T3) run the
whole row; per bit D0_k and D1_k come in on vertical metal2 from the top edge and Y_k leaves through the bottom edge."""
import sys, itertools, random, shutil
sys.argv = ['x', 'inv']
exec(open('run_checks.py').read().split('\nresults = {}')[0])
R = [G.fy(t) for t in G.TRK]          # track bottoms T1..T5
NB, X0, WT = 8, 90, 60
W = X0 + NB * WT
items = [('inv2', f'd{j}', (1, 0, 40 * j, 0, 1, 0), (0, 0, 40, H)) for j in range(2)] + [('fill10', 'f0', (1, 0, 80, 0, 1, 0), (0, 0, 10, H))]
items += [('tg2v', f'm{k}', (1, 0, X0 + WT * k, 0, 1, 0), (0, 0, WT, H)) for k in range(NB)]
write_use_file('mux2x8_h', items)
P = lambda l, x1, y1, x2, y2: f'box {x1} {y1} {x2} {y2}\npaint {l}\n'
extra = ''.join(P('m2', 40 * j + 9, R[1], 40 * j + 12, R[2] + 5) for j in range(2))   # Abar (T3) -> B (T2): second-stage input
extra += P('m2', 0, R[0], 59, R[0] + 5) + P('m2', 0, R[1], 59, R[1] + 5)                 # SEL and the stage-2 inputs in parallel
extra += P('m2', 9, R[2], 90, R[2] + 5)                                                    # Sbar (driver T3) -> tg2v Sbar track
extra += P('m2', 25, R[3], 87, R[3] + 5)                                                   # S on T4 out of the driver
extra += P('m1', 82, R[3], 87, R[3] + 5) + P('m2c', 82, R[3], 87, R[3] + 5)               # S jog: T4 -> m1 -> T2 inside the filler
extra += P('m1', 83, R[1], 86, R[3] + 5) + P('m1', 82, R[1], 87, R[1] + 5) + P('m2c', 82, R[1], 87, R[1] + 5)
extra += P('m2', 82, R[1], 90, R[1] + 5)
# tg2v pin columns (from the cell's own labels)
pin = {}
for l in open('tg2v.mag'):
    t = l.split()
    if t and t[0] == 'rlabel' and t[-1] in ('D0', 'D1', 'Y'): pin[t[-1]] = (int(t[2]), int(t[3]))
labels = f'box 1 {R[0]+2} 1 {R[0]+2}\nlabel SEL c m2\n' + f'box 85 {R[1]+2} 85 {R[1]+2}\nlabel S c m2\n' + f'box 85 {R[2]+2} 85 {R[2]+2}\nlabel Sbar c m2\n'
for k in range(NB):
    o = X0 + WT * k
    for n in ('D0', 'D1', 'Y'):
        x, y = pin[n]; labels += f'box {o + x} {y} {o + x} {y}\nlabel {n}_{k} c m2\n'
magic(HEAD + 'load mux2x8_h\nselect top cell\nflatten mux2x8\nload mux2x8\n' + extra + f'box -10 -10 {W+10} 110\nerase labels\n' + labels
      + 'box 0 4 0 4\nlabel GND c m1\nbox 0 %d 0 %d\nlabel Vdd c m1\nsave mux2x8\nquit -noprompt\n' % (H-4, H-4), 'mux2x8_gen')
n, why = drc_count(magic(drc_script('mux2x8'), 'mux2x8_drc')); print('DRC', n, why[:300])
write_use_file('mux2x8_pair', [('mux2x8', 'a0', (1, 0, 0, 0, 1, 0), (0, 0, W, H)), ('mux2x8', 'a1', (1, 0, W, 0, 1, 0), (0, 0, W, H)),
                               ('mux2x8', 'a2', (1, 0, 0, 0, -1, 2*H), (0, 0, W, H))])
n2, why2 = drc_count(magic(drc_script('mux2x8_pair'), 'mux2x8_pair_drc')); print('DRC abut+stack', n2, why2[:300])
print('special', special('mux2x8.mag')[0], special('mux2x8_pair.mag')[0])
magic(HEAD + 'load mux2x8\nextract all\next2sim labels on\next2sim\nquit -noprompt\n', 'mux2x8_ext')
dev = parse_sim('mux2x8.sim'); print('devices', len(dev), sorted(set((t, L, w) for t, g, s, d, L, w in dev)))
random.seed(1)
pats = [(0, 0, 255), (0, 255, 0), (1, 0, 255), (1, 255, 0), (0, 0x55, 0xAA), (1, 0x55, 0xAA)] + \
       [(random.randint(0, 1), random.randint(0, 255), random.randint(0, 255)) for _ in range(26)]
vecs = []
for s, d0, d1 in pats:
    v = {'SEL': s}; v.update({f'D0_{k}': (d0 >> k) & 1 for k in range(NB)}); v.update({f'D1_{k}': (d1 >> k) & 1 for k in range(NB)}); vecs.append(v)
nodes = ['SEL', 'S', 'Sbar'] + [f'D0_{k}' for k in range(NB)] + [f'D1_{k}' for k in range(NB)] + [f'Y_{k}' for k in range(NB)]
def exp(v):
    e = {f'Y_{k}': v[f'D1_{k}'] if v['SEL'] else v[f'D0_{k}'] for k in range(NB)}; e['S'] = v['SEL']; e['Sbar'] = 1 - v['SEL']; return e
ok, res, out = run_table('mux2x8', nodes, vecs, exp)
print('irsim', sum(r[3] for r in res), '/', len(res))
shutil.copy('mux2x8.mag', '../cells/mux2x8.mag')
# screenshot command file
o = ['stepsize 50', 'h Vdd', 'l GND', 'vector D0 ' + ' '.join(f'D0_{k}' for k in reversed(range(NB))),
     'vector D1 ' + ' '.join(f'D1_{k}' for k in reversed(range(NB))), 'vector Y ' + ' '.join(f'Y_{k}' for k in reversed(range(NB))),
     'ana SEL S Sbar D0 D1 Y']
for s, d0, d1 in pats[:8]:
    o += [('h ' if s else 'l ') + 'SEL'] + [('h ' if (d0 >> k) & 1 else 'l ') + f'D0_{k}' for k in range(NB)] \
         + [('h ' if (d1 >> k) & 1 else 'l ') + f'D1_{k}' for k in range(NB)] + ['s', 'd SEL S Sbar D0 D1 Y']
open('../cells/mux2x8.cmd', 'w').write('\n'.join(o) + '\n')
