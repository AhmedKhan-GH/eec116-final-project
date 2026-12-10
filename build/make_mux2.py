"""MUX2 = inv | tg2 abutted.  S comes in on T2 (the tg2 S track, extended to the west edge) and drops to the inverter input;
the inverter output (its Y riser) is tapped onto T3, the tg2 Sbar track.  D0, D1 enter from the top, Y leaves at the bottom."""
import sys, itertools, shutil
sys.argv = ['x', 'inv']
exec(open('run_checks.py').read().split('\nresults = {}')[0])
T = G.TRK; fy = G.fy
r = lambda row: fy(T[row])
write_use_file('mux2_h', [('inv', 'i0', (1, 0, 0, 0, 1, 0), (0, 0, 30, H)), ('tg2', 't0', (1, 0, 30, 0, 1, 0), (0, 0, 60, H))])
wire = (f'box 0 {r(1)} 30 {r(1)+5}\npaint m2\n'                 # S track extended across the inverter to the west edge
        f'box 3 {r(1)} 8 {r(1)+5}\npaint m2c\n'                  # S down to metal1 ...
        f'box 3 {r(1)} 8 {r(2)+5}\npaint m1\n'                   # ... and straight up to the inverter input via (T3)
        f'box 16 {r(2)} 21 {r(2)+5}\npaint m2c\n'                # inverter output riser -> T3
        f'box 16 {r(2)} 30 {r(2)+5}\npaint m2\n')                # ... joins the tg2 Sbar track
lab = lambda n, x, y: f'box {x} {y} {x} {y}\nlabel {n} c m2\n'
magic(HEAD + 'load mux2_h\nselect top cell\nflatten mux2\nload mux2\nbox -10 -10 100 110\nerase labels\n' + wire
      + lab('S', 1, r(1) + 2) + lab('D0', 35, H - 1) + lab('D1', 75, H - 1) + lab('Y', 55, 1) + lab('Sbar', 28, r(2) + 2)
      + 'box 0 4 0 4\nlabel GND c m1\nbox 0 %d 0 %d\nlabel Vdd c m1\nsave mux2\nquit -noprompt\n' % (H-4, H-4), 'mux2_gen')
n, why = drc_count(magic(drc_script('mux2'), 'mux2_drc')); print('DRC', n, why)
write_use_file('mux2_pair', [('mux2', 'a0', (1, 0, 0, 0, 1, 0), (0, 0, 90, H)), ('mux2', 'a1', (1, 0, 90, 0, 1, 0), (0, 0, 90, H)),
                             ('mux2', 'a2', (1, 0, 0, 0, -1, 2*H), (0, 0, 90, H))])
n2, why2 = drc_count(magic(drc_script('mux2_pair'), 'mux2_pair_drc')); print('DRC abut+stack', n2, why2)
print('special', special('mux2.mag')[0], special('mux2_pair.mag')[0])
magic(HEAD + 'load mux2\nextract all\next2sim labels on\next2sim\nquit -noprompt\n', 'mux2_ext')
dev = parse_sim('mux2.sim'); print('devices', len(dev), sorted(set((t, L, W) for t, g, s, d, L, W in dev)))
vecs = [dict(S=s_, D0=a, D1=b) for s_ in (0, 1, 0) for a, b in ((0, 0), (0, 1), (1, 0), (1, 1), (1, 0), (0, 1))]
ok, res, out = run_table('mux2', ['S', 'D0', 'D1', 'Y'], vecs, lambda v: {'Y': v['D1'] if v['S'] else v['D0']})
print('irsim', sum(r_[3] for r_ in res), '/', len(res))
shutil.copy('mux2.mag', '../cells/mux2.mag')
