"""8xAND2 row: buf (clear driver, SEL = clear_r -> Sbar = clear_r_b on T2) then 8 x and2 (nand2 + inv).
Each AND: A_k enters from the bottom edge (m2 drop to T0), B = clear_r_b on the T2 bus along the whole row,
Y_k leaves through the bottom edge (m2 drop from T1)."""
exec(open('make_blocks.py').read().split('# ---------------- full adder ----------------')[0])
import random
NB, X0, WA = 8, 40, 70
W = X0 + NB * WA
parts = [(G.buf, {}, 0, dict(SEL='SEL', Sbar='clrb', S='S2'))]
vc = []
for k in range(NB):
    o = X0 + WA * k
    parts += [(G.nand2, dict(rA=0, rB=2, rY=3), o, dict(A=f'A_{k}', B='clrb', Y=f'n_{k}')),
              (G.inv, dict(rA=3, rY=1), o + 40, dict(A=f'n_{k}', Y=f'Y_{k}'))]
    vc += [(f'A_{k}', o + 3, 0), (f'Y_{k}', o + 55, 1)]
row('and2x8', parts, [], W=W, vcols=vc, lpins=[('SEL', 0)])
y = lambda r: G.fy(T[r]) + 2
lab = f'box 1 {y(0)} 1 {y(0)}\nlabel SEL c m2\nbox {W//2} {y(2)} {W//2} {y(2)}\nlabel clrb c m2\n'
for k in range(NB):
    o = X0 + WA * k
    lab += f'box {o+5} 1 {o+5} 1\nlabel A_{k} c m2\nbox {o+57} 1 {o+57} 1\nlabel Y_{k} c m2\n'
magic(HEAD + 'load and2x8\n' + lab + f'box 1 4 1 4\nlabel GND c m1\nbox 1 {H-4} 1 {H-4}\nlabel Vdd c m1\nsave and2x8\nquit -noprompt\n', 'and2x8_lab')
n, why = drc_count(magic(drc_script('and2x8'), 'and2x8_drc')); print('DRC', n, why[:300])
write_use_file('and2x8_pair', [('and2x8', 'a0', (1, 0, 0, 0, 1, 0), (0, 0, W, H)), ('and2x8', 'a1', (1, 0, W, 0, 1, 0), (0, 0, W, H)),
                               ('and2x8', 'a2', (1, 0, 0, 0, -1, 2*H), (0, 0, W, H))])
n2, why2 = drc_count(magic(drc_script('and2x8_pair'), 'and2x8_pair_drc')); print('DRC abut+stack', n2, why2[:300])
print('special', special('and2x8.mag')[0], special('and2x8_pair.mag')[0])
magic(HEAD + 'load and2x8\nextract all\next2sim labels on\next2sim\nquit -noprompt\n', 'and2x8_ext')
dev = parse_sim('and2x8.sim'); print('devices', len(dev), sorted(set((t, L, w) for t, g, s, d, L, w in dev)))
random.seed(2)
pats = [(0, 0xFF), (1, 0xFF), (0, 0x55), (1, 0x55), (0, 0xAA), (1, 0xAA), (0, 0x00)] + [(random.randint(0, 1), random.randint(0, 255)) for _ in range(25)]
vecs = []
for s, a in pats:
    v = {'SEL': s}; v.update({f'A_{k}': (a >> k) & 1 for k in range(NB)}); vecs.append(v)
nodes = ['SEL', 'clrb'] + [f'A_{k}' for k in range(NB)] + [f'Y_{k}' for k in range(NB)]
def exp(v):
    e = {f'Y_{k}': 0 if v['SEL'] else v[f'A_{k}'] for k in range(NB)}; e['clrb'] = 1 - v['SEL']; return e
ok, res, out = run_table('and2x8', nodes, vecs, exp)
print('irsim', sum(r[3] for r in res), '/', len(res))
shutil.copy('and2x8.mag', '../cells/and2x8.mag')
o = ['stepsize 50', 'h Vdd', 'l GND', 'vector A ' + ' '.join(f'A_{k}' for k in reversed(range(NB))),
     'vector Y ' + ' '.join(f'Y_{k}' for k in reversed(range(NB))), 'ana SEL clrb A Y']
for s, a in pats[:7]:
    o += [('h ' if s else 'l ') + 'SEL'] + [('h ' if (a >> k) & 1 else 'l ') + f'A_{k}' for k in range(NB)] + ['s', 'd SEL clrb A Y']
open('../cells/and2x8.cmd', 'w').write('\n'.join(o) + '\n')
