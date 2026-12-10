"""NOR8 (zero detect) = nor4 | nor4 | and2.  nor4b.Y -> and2.B by abutment on T2 (extra via on nor4b's Y riser);
nor4a.Y -> and2.A over nor4b on metal4 (metal3 vertical stubs only).  Builds flat nor8.mag and checks it."""
import sys, itertools, shutil, random
sys.argv = ['x', 'inv']
exec(open('run_checks.py').read().split('\nresults = {}')[0])
R = [G.fy(t) for t in G.TRK]          # track bottoms: 24,33,42,51,60
write_use_file('nor8_h', [('nor4', 'a', (1, 0, 0, 0, 1, 0), (0, 0, 60, H)), ('nor4', 'b', (1, 0, 60, 0, 1, 0), (0, 0, 60, H)),
                          ('and2', 'c', (1, 0, 120, 0, 1, 0), (0, 0, 70, H))])
P = lambda l, x1, y1, x2, y2: f'box {x1} {y1} {x2} {y2}\npaint {l}\n'
extra = (P('m1', 105, R[1], 110, R[1]+5) + P('m2c', 105, R[1], 110, R[1]+5) + P('m2', 105, R[1], 120, R[1]+5)   # nor4b.Y onto T2
         + P('m2', 108, R[0], 120, R[0]+5)                                                                       # and2.A track west
         # nor4a.Y: m2 -> m3 (vertical stub up) -> m4 (horizontal over nor4b) -> m3 (vertical down) -> m2 on T1
         + P('m3c', 53, R[4], 58, R[4]+5) + P('m3', 53, R[4], 58, R[4]+14) + P('m4c', 53, R[4]+9, 58, R[4]+14)
         + P('m4', 53, R[4]+9, 115, R[4]+14) + P('m4c', 110, R[4]+9, 115, R[4]+14)
         + P('m3', 110, R[0], 115, R[4]+14) + P('m3c', 110, R[0], 115, R[0]+5))
lab = lambda n, x, r: f'box {x} {R[r]+2} {x} {R[r]+2}\nlabel {n} c m2\n'
labels = ''.join(lab(n, 1, r) for n, r in zip('ABCD', range(4))) + ''.join(lab(n, 61, r) for n, r in zip('EFGH', range(4))) + lab('Y', 189, 3)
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
