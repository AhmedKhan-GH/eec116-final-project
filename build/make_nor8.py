"""NOR8 (zero detect) = nor4 | and2 | nor4, plain tiling (no mirrored cell), as in the hand stick diagram. Metal1/metal2 only:
nor4a.Y tapped on T0 -> and2.A by abutment; nor4b.Y tapped just above GND -> west on a low metal2 lane under the
and2 -> up to T1 -> and2.B."""
import sys, itertools, shutil, random
sys.argv = ['x', 'inv']
exec(open('run_checks.py').read().split('\nresults = {}')[0])
R = [G.fy(t) for t in G.TRK]          # track bottoms: 24,33,42,51,60
write_use_file('nor8_h', [('nor4', 'a', (1, 0, 0, 0, 1, 0), (0, 0, 60, H)), ('and2', 'c', (1, 0, 60, 0, 1, 0), (0, 0, 70, H)),
                          ('nor4', 'b', (1, 0, 130, 0, 1, 0), (0, 0, 60, H))])
P = lambda l, x1, y1, x2, y2: f'box {x1} {y1} {x2} {y2}\npaint {l}\n'
extra = (P('m2c', 45, R[0], 50, R[0]+5) + P('m2', 50, R[0], 60, R[0]+5)          # nor4a.Y riser -> T1 -> and2.A
         + P('m1', 176, 13, 185, 18) + P('m2c', 180, 13, 185, 18) + P('m2', 124, 13, 185, 18)  # nor4b.Y riser -> m1 jog east of the ndc -> low lane west
         + P('m2', 124, 13, 129, R[4] + 5) + P('m2', 74, R[4], 129, R[4] + 5)    # -> up between and2 and nor4b, west on T4
         + P('m2', 74, R[1], 79, R[4] + 5))                                       # -> down onto the and2.B via (T1)
extra += f'box 120 {R[3]} 124 {R[3] + 5}\nerase m2\n'; extra += f'box 129 {R[3]} 130 {R[3] + 5}\nerase m2\n'                          # and2's unused Y stub on T3 (Y leaves at x 115)
# top-down data flow: inputs drop in on vertical metal2 from the top edge, Y leaves through the bottom edge
E = lambda x1, y1, x2, y2: f'box {x1} {y1} {x2} {y2}\nerase m2\n'
cols = {'A': (3, 0), 'B': (14, 1), 'C': (24, 2), 'D': (34, 3),                     # nor4  : via x, track
        'E': (133, 0), 'F': (144, 1), 'G': (154, 2), 'H': (164, 3)}                 # nor4b : via x, track
for n, (x, r) in cols.items():
    extra += E(0 if x < 60 else 130, R[r], x, R[r] + 5)                          # drop the west-edge stubs (all erases first)
extra += E(180, R[4], 190, R[4] + 5)                                             # nor4b's own Y stub on T4 (unused)
for n, (x, r) in cols.items():
    extra += P('m2', x, R[r], x + 5, H)                                              # vertical m2 to the top edge
extra += P('m1', 115, R[0], 120, R[0] + 5) + P('m2c', 115, R[0], 120, R[0] + 5) + P('m2', 115, 0, 120, R[0] + 5)   # Y: inverter riser -> bottom edge
labels = ''.join(f'box {x+2} {H-1} {x+2} {H-1}\nlabel {n} c m2\n' for n, (x, r) in cols.items()) + f'box 117 1 117 1\nlabel Y c m2\n'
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
