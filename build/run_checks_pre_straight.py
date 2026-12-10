#!/usr/bin/env python3
"""Generate every library cell, then verify: DRC (single / abutted pair / flipped stacks / mixed row), special rules,
extraction netlist, irsim truth tables.  Writes ../cells/*.mag and results.json.   usage: python3 run_checks.py [cell ...]"""
import sys, os, re, json, itertools, subprocess, shutil
import gen_lib as G
B = os.path.dirname(os.path.abspath(__file__)); os.chdir(B)
CELLS = sys.argv[1:] or list(G.CELLS)
PRM = '/usr/lib/x86_64-linux-gnu/irsim/prm/tsmc18.10.nxxx.1.8.prm'
IRSIM = '/usr/lib/x86_64-linux-gnu/irsim/tcl/irsimexec'
H = G.H

def magic(script, name):
    open(name + '.tcl', 'w').write(script)
    r = subprocess.run(['timeout', '300', 'magic', '-dnull', '-noconsole', name + '.tcl'], capture_output=True, text=True)
    open(name + '.log', 'w').write(r.stdout + r.stderr)
    return r.stdout + r.stderr

HEAD = f'tech load "{G.TECH}"\nsnap lambda\n'
def drc_script(cell, extra=''):
    return HEAD + f'load {cell}\n' + extra + 'drc check\ndrc catchup\nputs "DRC_TOTAL=[drc list count total]"\nputs "DRC_WHY=[drc listall why]"\nquit -noprompt\n'
def drc_count(out):
    m = re.search(r'DRC_TOTAL=(\d+)', out); w = re.search(r'DRC_WHY=(.*)', out)
    return int(m.group(1)), (w.group(1) if w else '')

def bbox_of(c):
    xs1 = min(r[1] for r in c.r); ys1 = min(r[2] for r in c.r); xs2 = max(r[3] for r in c.r); ys2 = max(r[4] for r in c.r)
    return xs1, ys1, xs2, ys2
def write_use_file(name, items):
    """items: (cellname, id, transform(a,b,c,d,e,f), bbox) -> hand-written .mag with child instances"""
    o = ['magic', 'tech scmos', 'timestamp 0']
    for (cn, ci, T, bb) in items:
        a, b, c, d, e, f = T
        X = [a*bb[0] + b*bb[1] + c, a*bb[2] + b*bb[3] + c]; Y = [d*bb[0] + e*bb[1] + f, d*bb[2] + e*bb[3] + f]
        o += [f'use {cn} {ci}', 'timestamp 0', 'transform ' + ' '.join(map(str, T)), f'box {min(X)} {min(Y)} {max(X)} {max(Y)}']
    o.append('<< end >>')
    open(name + '.mag', 'w').write('\n'.join(o) + '\n')

def special(fn):
    r = subprocess.run([sys.executable, 'check_special.py', fn], capture_output=True, text=True)
    return ('PASS' if r.returncode == 0 else 'FAIL'), r.stdout

def parse_sim(fn):
    dev = []
    for l in open(fn):
        t = l.split()
        if t and t[0] in ('n', 'p'): dev.append((t[0], t[1], t[2], t[3], int(t[4]), int(t[5])))
    return dev

def irsim(cell, cmds):
    open(cell + '_t.cmd', 'w').write('\n'.join(cmds) + '\n')
    r = subprocess.run(f'echo exit | timeout 120 {IRSIM} -- {PRM} {cell}.sim -@ {cell}_t.cmd', shell=True, capture_output=True, text=True)
    return r.stdout

def read_d(out):
    rows, prev = [], False                      # irsim wraps long 'd' output: join consecutive node=value lines
    for l in out.splitlines():
        hit = bool(re.match(r'^[\w#]+=[\w]', l.strip()))
        if hit:
            kv = dict(re.findall(r'([\w#]+)=(\w)', l))
            if prev: rows[-1].update(kv)
            else: rows.append(kv)
        prev = hit
    return rows

def drive(sig, v): return f"{'h' if v else 'l'} {sig}"
def run_table(cell, nodes, vecs, expect_fn):
    """vecs: list of dict input->0/1 ; expect_fn(vec)->dict output->0/1 (or None to skip) ; one 's' + 'd' per vec"""
    cmd = ['stepsize 100', 'h Vdd', 'l GND']
    for v in vecs:
        cmd += [drive(k, x) for k, x in v.items()] + ['s', 'd ' + ' '.join(nodes)]
    out = irsim(cell, cmd); rows = read_d(out); res = []; ok = len(rows) == len(vecs)
    for v, r in zip(vecs, rows):
        e = expect_fn(v); got = {k: r.get(k) for k in e}
        good = all(got[k] == str(e[k]) for k in e) and all(r.get(k) == str(x) for k, x in v.items())
        ok &= good; res.append((dict(v), got, e, good))
    return ok, res, out

# ----- per-cell functional tests -----
def test_inv(): return run_table('inv', ['A', 'Y'], [{'A': 0}, {'A': 1}, {'A': 0}], lambda v: {'Y': 1 - v['A']})
def test_inv2():
    vecs = [dict(A=a, B=b) for a, b in itertools.product((0, 1), repeat=2)]
    return run_table('inv2', ['A', 'B', 'Abar', 'Bbar'], vecs, lambda v: {'Abar': 1 - v['A'], 'Bbar': 1 - v['B']})
def test_nand2():
    vecs = [dict(A=a, B=b) for a, b in itertools.product((0, 1), repeat=2)]
    return run_table('nand2', ['A', 'B', 'Y'], vecs, lambda v: {'Y': 1 - (v['A'] & v['B'])})
def test_tg():
    # on: S=1,Sbar=0 passes both values; off: S=0,Sbar=1 must hold the stored value while A toggles
    seq = [dict(S=1, Sbar=0, A=0), dict(S=1, Sbar=0, A=1), dict(S=0, Sbar=1, A=0), dict(S=0, Sbar=1, A=1),
           dict(S=1, Sbar=0, A=0), dict(S=0, Sbar=1, A=1), dict(S=0, Sbar=1, A=0)]
    exp = [0, 1, 1, 1, 0, 0, 0]   # Y after each step (charge storage when off)
    it = iter(exp)
    return run_table('tg', ['S', 'Sbar', 'A', 'Y'], seq, lambda v: {'Y': next(it)})
def test_tg2():
    seq = []; exp = []
    # all 8 (D0,D1,S) with Sbar = ~S: Y must equal the selected input, in two sweep orders so every pair of transitions occurs
    for S in (0, 1, 0):
        for d0, d1 in ((0, 0), (0, 1), (1, 0), (1, 1), (1, 0), (0, 1)):
            seq.append(dict(S=S, Sbar=1 - S, D0=d0, D1=d1)); exp.append(d1 if S else d0)
    it = iter(exp)
    return run_table('tg2', ['S', 'Sbar', 'D0', 'D1', 'Y'], seq, lambda v: {'Y': next(it)})
def test_tg2v():
    seq = []; exp = []
    for S in (0, 1, 0):
        for d0, d1 in ((0, 0), (0, 1), (1, 0), (1, 1), (1, 0), (0, 1)):
            seq.append(dict(S=S, Sbar=1 - S, D0=d0, D1=d1)); exp.append(d1 if S else d0)
    it = iter(exp)
    return run_table('tg2v', ['S', 'Sbar', 'D0', 'D1', 'Y'], seq, lambda v: {'Y': next(it)})
def test_seldrv():
    return run_table('seldrv', ['SEL', 'Sbar', 'S'], [{'SEL': 0}, {'SEL': 1}, {'SEL': 0}, {'SEL': 1}], lambda v: {'Sbar': 1 - v['SEL'], 'S': v['SEL']})
def test_muxdrv():
    return run_table('muxdrv', ['SEL', 'Sbar', 'S'], [{'SEL': 0}, {'SEL': 1}, {'SEL': 0}, {'SEL': 1}], lambda v: {'Sbar': 1 - v['SEL'], 'S': v['SEL']})
def test_nor4():
    vecs = [dict(A=a, B=b, C=c, D=d) for a, b, c, d in itertools.product((0, 1), repeat=4)]
    return run_table('nor4', ['A', 'B', 'C', 'D', 'Y'], vecs, lambda v: {'Y': 1 - (v['A'] | v['B'] | v['C'] | v['D'])})
def test_nor4r():
    vecs = [dict(A=a, B=b, C=c, D=d) for a, b, c, d in itertools.product((0, 1), repeat=4)]
    return run_table('nor4r', ['A', 'B', 'C', 'D', 'Y'], vecs, lambda v: {'Y': 1 - (v['A'] | v['B'] | v['C'] | v['D'])})
TESTS = {'muxdrv': test_muxdrv, 'seldrv': test_seldrv, 'tg2v': test_tg2v, 'nor4': test_nor4, 'nor4r': test_nor4r, 'inv': test_inv, 'inv2': test_inv2, 'nand2': test_nand2, 'tg': test_tg, 'tg2': test_tg2}
NETLIST = {  # (type, gate, {src,drain})  ; 'x' = any unnamed internal node
    'inv': {('p', 'A', frozenset({'Vdd', 'Y'})), ('n', 'A', frozenset({'GND', 'Y'}))},
    'inv2': {('p', 'A', frozenset({'Vdd', 'Abar'})), ('n', 'A', frozenset({'GND', 'Abar'})),
             ('p', 'B', frozenset({'Vdd', 'Bbar'})), ('n', 'B', frozenset({'GND', 'Bbar'}))},
    'nand2': {('p', 'A', frozenset({'Vdd', 'Y'})), ('p', 'B', frozenset({'Vdd', 'Y'})),
              ('n', 'A', frozenset({'x', 'GND'})), ('n', 'B', frozenset({'x', 'Y'}))},
    'nor4': {('n', 'A', frozenset({'GND', 'Y'})), ('n', 'B', frozenset({'GND', 'Y'})), ('n', 'C', frozenset({'GND', 'Y'})),
             ('n', 'D', frozenset({'GND', 'Y'})), ('p', 'A', frozenset({'Vdd', 'x'})), ('p', 'B', frozenset({'x'})),
             ('p', 'C', frozenset({'x'})), ('p', 'D', frozenset({'x', 'Y'}))},
    'nor4r': {('n', 'A', frozenset({'GND', 'Y'})), ('n', 'B', frozenset({'GND', 'Y'})), ('n', 'C', frozenset({'GND', 'Y'})),
             ('n', 'D', frozenset({'GND', 'Y'})), ('p', 'A', frozenset({'Vdd', 'x'})), ('p', 'B', frozenset({'x'})),
             ('p', 'C', frozenset({'x'})), ('p', 'D', frozenset({'x', 'Y'}))},
    'tg': {('n', 'S', frozenset({'A', 'Y'})), ('p', 'Sbar', frozenset({'A', 'Y'}))},
    'muxdrv': {('n', 'SEL', frozenset({'GND', 'Sbar'})), ('p', 'SEL', frozenset({'Vdd', 'Sbar'})),
               ('n', 'Sbar', frozenset({'GND', 'S'})), ('p', 'Sbar', frozenset({'Vdd', 'S'}))},
    'seldrv': {('n', 'SEL', frozenset({'GND', 'Sbar'})), ('p', 'SEL', frozenset({'Vdd', 'Sbar'})),
               ('n', 'Sbar', frozenset({'GND', 'S'})), ('p', 'Sbar', frozenset({'Vdd', 'S'}))},
    'tg2v': {('n', 'Sbar', frozenset({'D0', 'Y'})), ('p', 'S', frozenset({'D0', 'Y'})),
            ('n', 'S', frozenset({'D1', 'Y'})), ('p', 'Sbar', frozenset({'D1', 'Y'}))},
    'tg2': {('n', 'Sbar', frozenset({'D0', 'Y'})), ('p', 'S', frozenset({'D0', 'Y'})),
            ('n', 'S', frozenset({'D1', 'Y'})), ('p', 'Sbar', frozenset({'D1', 'Y'}))},
}

results = {}
for name in CELLS:
    c = G.CELLS[name](); W = c.W; R = {'W': W, 'H': H}
    for f in (name + '.mag', name + '.ext', name + '.sim', name + '.nodes'):
        if os.path.exists(f): os.remove(f)
    open(name + '_gen.tcl', 'w').write(c.tcl() + 'quit -noprompt\n')
    magic(c.tcl() + 'quit -noprompt\n', name + '_gen')
    n, why = drc_count(magic(drc_script(name), name + '_drc')); R['drc_single'] = n; R['drc_single_why'] = why
    # extraction
    magic(HEAD + f'load {name}\nextract all\next2sim labels on\next2sim\nquit -noprompt\n', name + '_ext')
    dev = parse_sim(name + '.sim'); R['n_nmos'] = sum(1 for d in dev if d[0] == 'n'); R['n_pmos'] = sum(1 for d in dev if d[0] == 'p')
    R['devices'] = dev
    pins = {nm for nm in ('Vdd', 'GND') } | set(c.tr)
    canon = set()
    for (t, g, s, d, L, Wd) in dev:
        f = lambda x: x if x in pins else 'x'
        canon.add((t, f(g), frozenset({f(s), f(d)})))
    R['netlist_match'] = (canon == NETLIST[name]); R['netlist_expected'] = sorted(map(str, NETLIST[name])); R['netlist_got'] = sorted(map(str, canon))
    WNP = {'muxdrv': (8, 12)}.get(name, (4, 6))             # the mux select driver is the one deliberately upsized cell
    R['sizes_ok'] = all(L == 2 and Wd == (WNP[0] if t == 'n' else WNP[1]) for (t, g, s, d, L, Wd) in dev)
    ok, res, out = TESTS[name](); R['irsim_ok'] = ok; R['irsim_rows'] = [[a, b, e, g] for a, b, e, g in res]
    R['irsim_n'] = len(res); R['irsim_pass'] = sum(1 for r in res if r[3])
    sp, spout = special(name + '.mag'); R['special'] = sp; R['special_out'] = spout
    # pair, stacks
    bb = bbox_of(c)
    I = (1, 0, 0, 0, 1, 0)
    write_use_file(name + '_pair', [(name, 'a0', I, bb), (name, 'a1', (1, 0, W, 0, 1, 0), bb)])
    n, why = drc_count(magic(drc_script(name + '_pair'), name + '_pair_drc')); R['drc_pair'] = n; R['drc_pair_why'] = why
    R['special_pair'] = special(name + '_pair.mag')[0]
    write_use_file(name + '_stack', [(name, 'a0', I, bb), (name, 'a1', (1, 0, 0, 0, -1, 2 * H), bb)])
    n, why = drc_count(magic(drc_script(name + '_stack'), name + '_stack_drc')); R['drc_stack'] = n; R['drc_stack_why'] = why
    R['special_stack'] = special(name + '_stack.mag')[0]
    # flipped below (shared GND), and 2x2 quad: row + flipped row above, 3 high
    write_use_file(name + '_stackG', [(name, 'a0', I, bb), (name, 'a1', (1, 0, 0, 0, -1, 0), bb)])
    n, why = drc_count(magic(drc_script(name + '_stackG'), name + '_stackG_drc')); R['drc_stackG'] = n; R['drc_stackG_why'] = why
    items = []
    for i in range(2):
        for j in range(3):
            T = (1, 0, W * i, 0, 1, 0) if j % 2 == 0 else (1, 0, W * i, 0, -1, (j + 1) * H)
            T = (1, 0, W * i, 0, 1, j * H) if j % 2 == 0 else (1, 0, W * i, 0, -1, (j + 1) * H)
            items.append((name, f'q{i}{j}', T, bb))
    write_use_file(name + '_quad', items)
    n, why = drc_count(magic(drc_script(name + '_quad'), name + '_quad_drc')); R['drc_quad'] = n; R['drc_quad_why'] = why
    R['special_quad'] = special(name + '_quad.mag')[0]
    results[name] = R
    shutil.copy(name + '.mag', f'../cells/{name}.mag')
    print(f"{name}: W={W} H={H} N={R['n_nmos']} P={R['n_pmos']} DRC single={R['drc_single']} pair={R['drc_pair']} stack={R['drc_stack']} stackG={R['drc_stackG']} quad={R['drc_quad']} special={R['special']}/{R['special_pair']}/{R['special_stack']}/{R['special_quad']} netlist={R['netlist_match']} sizes={R['sizes_ok']} irsim={R['irsim_pass']}/{R['irsim_n']}")
old = json.load(open('results.json')) if os.path.exists('results.json') else {}
old.update(results); json.dump(old, open('results.json', 'w'), indent=1, default=str)
