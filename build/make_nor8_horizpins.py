"""NOR8 (zero detect) = nor4 | and2 | nor4r (mirrored nor4 from gen_lib), as in the hand stick diagram. Metal1/metal2 only:
nor4a.Y tapped on T1 -> and2.A by abutment; nor4b.Y tapped on T2 -> west along T2 (free over the inverter) -> and2.B."""
import sys, itertools, shutil, random
sys.argv = ['x', 'inv']
exec(open('run_checks.py').read().split('\nresults = {}')[0])
R = [G.fy(t) for t in G.TRK]          # track bottoms: 24,33,42,51,60
write_use_file('nor8_h', [('nor4', 'a', (1, 0, 0, 0, 1, 0), (0, 0, 60, H)), ('and2', 'c', (1, 0, 60, 0, 1, 0), (0, 0, 70, H)),
                          ('nor4r', 'b', (1, 0, 130, 0, 1, 0), (0, 0, 60, H))])
P = lambda l, x1, y1, x2, y2: f'box {x1} {y1} {x2} {y2}\npaint {l}\n'
extra = (P('m2c', 45, R[0], 50, R[0]+5) + P('m2', 50, R[0], 60, R[0]+5)          # nor4a.Y riser -> T1 -> and2.A
         + P('m2c', 132, R[1], 137, R[1]+5) + P('m2', 74, R[1], 132, R[1]+5))    # nor4b.Y riser -> T2 -> and2.B
lab = lambda n, x, r: f'box {x} {R[r]+2} {x} {R[r]+2}\nlabel {n} c m2\n'
labels = ''.join(lab(n, 1, r) for n, r in zip('ABCD', range(4))) + ''.join(lab(n, 189, r) for n, r in zip('EFGH', range(4))) + lab('Y', 125, 3)
magic(HEAD + 'load nor8_h\nselect top cell\nflatten nor8\nload nor8\n' + extra + 'box -10 -10 200 110\nerase labels\n' + labels
      + 'box 0 4 0 4\nlabel GND c m1\nbox 0 %d 0 %d\nlabel Vdd c m1\nsave nor8\nquit -noprompt\n' % (H-4, H-4), 'nor8_gen')
n, why = drc_count(magic(drc_script('nor8'), 'nor8_drc')); print('DRC', n, why[:300])
write_use_file('nor8_pair', [('nor8', 'a0', (1, 0, 0, 0, 1, 0), (0, 0, 190, H)), ('nor8', 'a1', (1, 0, 190, 0, 1, 0), (0, 0, 190, H)),
                             ('nor8', 'a2', (1, 0, 0, 0, -1, 2*H), (0, 0, 190, H))])
n2, why2 = drc_count(magic(drc_script('nor8_pair'), 'nor8_pair_drc')); print('DRC abut+stack', n2, why2[:300])
print('special', special('nor8.mag')[0], special('nor8_pair.mag')[0])
magic(HEAD + 'load nor8\nextract all\next2sim labels on\next2sim\nquit -noprompt\n', 'nor8_ext')
dev = parse_sim('nor8.sim'); print('devices', len(dev), sorted(set((t, L, W) for t, g, s, d, L, W in dev)))
vecs = [dict(zip('ABCDEFGH', v)) for v in itertools.product((0, 1), repeat=8)]
ok, res, out = run_table('nor8', list('ABCDEFGH') + ['Y'], vecs, lambda v: {'Y': int(not any(v.values()))})
print('irsim', sum(r[3] for r in res), '/', len(res))
shutil.copy('nor8.mag', '../cells/nor8.mag')
