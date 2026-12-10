"""8xMUX2 row: select driver (2 x inv2 in parallel, each wired as a two-stage buffer SEL -> Sbar -> S)
followed by 8 abutted tg2 cells, one per bit.  S (T4) and Sbar (T3) run the full row on metal2.
Per bit: D0_k (T5), D1_k (T2), Y_k (T1);  Y_k = SEL ? D1_k : D0_k.  Metal1/metal2 only."""
import sys, itertools, random, shutil
sys.argv = ['x', 'inv']
exec(open('run_checks.py').read().split('\nresults = {}')[0])
R = [G.fy(t) for t in G.TRK]          # track bottoms T1..T5
NB, X0, WT = 8, 80, 50
W = X0 + NB * WT
items = [('inv2', f'd{j}', (1, 0, 40 * j, 0, 1, 0), (0, 0, 40, H)) for j in range(2)]
items += [('tg2', f'm{k}', (1, 0, X0 + WT * k, 0, 1, 0), (0, 0, WT, H)) for k in range(NB)]
write_use_file('mux2x8_h', items)
P = lambda l, x1, y1, x2, y2: f'box {x1} {y1} {x2} {y2}\npaint {l}\n'
extra = ''.join(P('m2', 40 * j + 9, R[1], 40 * j + 12, R[2] + 5) for j in range(2))   # Abar (T3) -> B (T2): second stage input
extra += P('m2', 0, R[0], 59, R[0] + 5) + P('m2', 0, R[1], 59, R[1] + 5)                 # SEL and stage-2 inputs in parallel
extra += P('m2', 9, R[2], X0 + WT * (NB - 1) + 29, R[2] + 5)                              # Sbar across the row
extra += P('m2', 25, R[3], X0 + WT * (NB - 1) + 18, R[3] + 5)                             # S across the row
lab = lambda n, x, r: f'box {x} {R[r]+2} {x} {R[r]+2}\nlabel {n} c m2\n'
labels = lab('SEL', 1, 0) + lab('Sbar', 70, 2) + lab('S', 70, 3)
for k in range(NB):
    o = X0 + WT * k
    labels += lab(f'D0_{k}', o + 1, 4) + lab(f'D1_{k}', o + 1, 1) + lab(f'Y_{k}', o + 49, 0)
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
