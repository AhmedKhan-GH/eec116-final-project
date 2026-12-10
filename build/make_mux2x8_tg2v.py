"""8xMUX2 row, top-down data flow: muxdrv (select driver SEL -> Sbar -> S, inv2 footprint with 8/12 lambda devices) then 8 x tg2v.
S (T2) and Sbar (T3) leave muxdrv on the east edge and run the whole row; per bit D0_k and D1_k come in on vertical
metal2 from the top edge and Y_k leaves through the bottom edge."""
import sys, itertools, random, shutil
sys.argv = ['x', 'inv']
exec(open('run_checks.py').read().split('\nresults = {}')[0])
R = [G.fy(t) for t in G.TRK]          # track bottoms T1..T5
NB, X0, WT = 8, 40, 60
W = X0 + NB * WT
items = [('muxdrv', 'drv', (1, 0, 0, 0, 1, 0), (0, 0, X0, H))]
items += [('tg2v', f'm{k}', (1, 0, X0 + WT * k, 0, 1, 0), (0, 0, WT, H)) for k in range(NB)]
write_use_file('mux2x8_h', items)
extra = ''
# tg2v pin columns (from the cell's own labels)
pin = {}
for l in open('tg2v.mag'):
    t = l.split()
    if t and t[0] == 'rlabel' and t[-1] in ('D0', 'D1', 'Y'): pin[t[-1]] = (int(t[2]), int(t[3]))
labels = f'box 1 {R[0]+2} 1 {R[0]+2}\nlabel SEL c m2\n' + f'box 38 {R[1]+2} 38 {R[1]+2}\nlabel S c m2\n' + f'box 38 {R[2]+2} 38 {R[2]+2}\nlabel Sbar c m2\n'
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
