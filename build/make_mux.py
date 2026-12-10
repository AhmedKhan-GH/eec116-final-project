"""mux2 (one bit): inv_pair | tg_pair | inv, 130 x 93 (the core bridges the 40 to the 170 bit pitch).  Y = S ? D1 : D0.  Built by make_core.py; this script checks it
(DRC alone / abutted / stacked, special rules, extraction) and runs its irsim truth table.  Writes ../cells/mux2.mag, mux2.cmd."""
exec(open('make_blocks.py').read().split('# ---------------- full adder ----------------')[0])
W = 130
n, why = drc_count(magic(drc_script('mux2'), 'mux2_drc')); print('DRC', n, why[:300])
write_use_file('mux2_pair', [('mux2', 'a0', (1, 0, 0, 0, 1, 0), (0, 0, W, H)), ('mux2', 'a1', (1, 0, W, 0, 1, 0), (0, 0, W, H)),
                            ('mux2', 'a2', (1, 0, 0, 0, -1, 2*H), (0, 0, W, H))])
n2, why2 = drc_count(magic(drc_script('mux2_pair'), 'mux2_pair_drc')); print('DRC abut+stack', n2, why2[:300])
print('special', special('mux2.mag')[0], special('mux2_pair.mag')[0])
magic(HEAD + 'load mux2\nextract all\next2sim labels on\next2sim\nquit -noprompt\n', 'mux2_ext')
dev = parse_sim('mux2.sim'); print('devices', len(dev), sorted(set((t, L, w) for t, g, s, d, L, w in dev)))
vecs = [dict(S=s, Sbar=1 - s, D0=a, D1=b) for s in (0, 1) for a in (0, 1) for b in (0, 1)]
nodes = ['S', 'Sbar', 'D0', 'D1', 'Y']
ok, res, out = run_table('mux2', nodes, vecs, lambda v: {'Y': v['D1'] if v['S'] else v['D0']})
print('irsim', sum(r[3] for r in res), '/', len(res))
shutil.copy('mux2.mag', '../cells/mux2.mag')
o = ['stepsize 50', 'h Vdd', 'l GND', 'ana S D0 D1 Y']
for v in vecs:
    o += [('h ' if v[k] else 'l ') + k for k in ('S', 'Sbar', 'D0', 'D1')] + ['s', 'd S D0 D1 Y']
open('../cells/mux2.cmd', 'w').write('\n'.join(o) + '\n')
