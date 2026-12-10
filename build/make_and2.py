"""AND2 = nand2 | inv abutted (nand2.Y and inv.A share track T3). Builds a flat and2.mag and checks it."""
import sys, re, itertools, shutil
sys.argv = ['x', 'inv']
exec(open('run_checks.py').read().split('\nresults = {}')[0])
T = G.TRK; fy = G.fy
write_use_file('and2_h', [('nand2', 'n0', (1, 0, 0, 0, 1, 0), (0, 0, 40, H)), ('inv', 'i0', (1, 0, 40, 0, 1, 0), (0, 0, 30, H))])
lab = lambda n, x, row: f'box {x} {fy(T[row])+2} {x} {fy(T[row])+2}\nlabel {n} c m2\n'
magic(HEAD + 'load and2_h\nselect top cell\nflatten and2\nload and2\nbox -10 -10 80 110\nerase labels\n'
      + lab('A', 1, 0) + lab('B', 1, 1) + lab('Y', 69, 3)
      + 'box 0 4 0 4\nlabel GND c m1\nbox 0 %d 0 %d\nlabel Vdd c m1\nsave and2\nquit -noprompt\n' % (H-4, H-4), 'and2_gen')
n, why = drc_count(magic(drc_script('and2'), 'and2_drc')); print('DRC', n, why)
write_use_file('and2_pair', [('and2', 'a0', (1, 0, 0, 0, 1, 0), (0, 0, 70, H)), ('and2', 'a1', (1, 0, 70, 0, 1, 0), (0, 0, 70, H)),
                             ('and2', 'a2', (1, 0, 0, 0, -1, 2*H), (0, 0, 70, H))])
n2, why2 = drc_count(magic(drc_script('and2_pair'), 'and2_pair_drc')); print('DRC abut+stack', n2, why2)
print('special', special('and2.mag')[0], special('and2_pair.mag')[0])
magic(HEAD + 'load and2\nextract all\next2sim labels on\next2sim\nquit -noprompt\n', 'and2_ext')
dev = parse_sim('and2.sim'); print('devices', len(dev), sorted(set((t, L, W) for t, g, s, d, L, W in dev)))
vecs = [dict(A=a, B=b) for a, b in itertools.product((0, 1), repeat=2)]
ok, res, out = run_table('and2', ['A', 'B', 'Y'], vecs, lambda v: {'Y': v['A'] & v['B']})
print('irsim', sum(r[3] for r in res), '/', len(res), [ (r[0], r[1]) for r in res])
shutil.copy('and2.mag', '../cells/and2.mag')
