#!/usr/bin/env python3
"""[vertical-pin variant] Small m1 maze router used to find the tg / tg2 wiring (stage-1 rework).  m1 wires 3 wide, spacing 3, offset
m1-m2 vias (5x5, only in poly-free windows), poly-contact pads (poly 6x6 / pc 4x4 / m1 4x4) on the cut gate columns.
usage: route_tg.py tg2|tg  W  seconds  seed  -> writes tg2_route_W<W>.json (list of rects + vias + pad heights)"""
import heapq, random, itertools, sys, json, time, os
Y = [27 + 9 * i for i in range(5)]
CFG = {
 'tg2': dict(nets=['D0', 'D1', 'Y', 'S', 'Sbar'],
             cont={'D0N': ('D0', 4, 11), 'D0P': ('D0', 4, 82), 'YN': ('Y', 14, 11), 'YP': ('Y', 14, 82), 'D1N': ('D1', 24, 11), 'D1P': ('D1', 24, 82)},
             gate={('N', 10): 'Sbar', ('P', 10): 'S', ('N', 20): 'S', ('P', 20): 'Sbar'}),
 'tg':  dict(nets=['A', 'Y', 'S', 'Sbar'],
             cont={'AN': ('A', 4, 11), 'AP': ('A', 4, 82), 'YN': ('Y', 14, 11), 'YP': ('Y', 14, 82)},
             gate={('N', 10): 'S', ('P', 10): 'Sbar'}),
}
class R:
    def __init__(s, cell, W):
        s.cfg = CFG[cell]; s.W = W; s.nets = s.cfg['nets']
        s.polyx = list(range(0, W, 10)); s.xmin, s.xmax = 2, W - 1
        s.rowsof = None
    def init(s):
        st = dict(own={}, conn={n: set() for n in s.nets}, shapes={n: [] for n in s.nets}, vias=[], pads={}, padpoly=[])
        for k, (n, x, y) in s.cfg['cont'].items(): s.put(st, n, x, y, x + 4, y + 4); st['shapes'][n].append((x, y, x + 4, y + 4))
        return st
    def put(s, st, n, x1, y1, x2, y2):
        for x in range(x1, x2):
            for y in range(y1, y2): st['own'][(x, y)] = n
    def free(s, st, net, x1, y1, x2, y2):
        o = st['own']
        fy = lambda y: y - sum(1 for d in DEL if d < y)
        lo = max(p for p in range(y1 - 10, y1 + 1) if fy(y1) - fy(p) >= 3)          # 3-lambda spacing measured after compaction
        hi = min(p for p in range(y2, y2 + 11) if fy(p) - fy(y2) >= 3)
        for x in range(x1 - 3, x2 + 3):
            for y in range(lo, hi):
                q = o.get((x, y))
                if q is not None and q != net: return False
        return True
    def span(s, st, n, newpx=None):
        xs = [px for (m, px, py) in st['vias'] if m == n] + ([newpx] if newpx is not None else [])
        if n in ('S', 'Sbar'): return (0, s.W)
        if not xs: return None
        return (min(xs), max(xs) + 5)
    def vcol(s, st, n, newpx=None):
        """vertical m2 column of a data net: from its leftmost via to the top (D0, D1) or bottom (Y) cell edge"""
        if n in ('S', 'Sbar'): return None
        xs = [px for (m, px, py) in st['vias'] if m == n] + ([newpx] if newpx is not None else [])
        if not xs: return None
        x = min(xs); r = Y[s.rowsof[n]]
        return (x, 0, x + 5, r + 5) if n == 'Y' else (x, r, x + 5, 99)
    def pc_hits_track(s, st, pc, newvia=None):
        for n in s.nets:
            nx = newvia[1] if newvia and newvia[0] == n else None
            sp = s.span(st, n, nx)
            if sp is not None:
                r = Y[s.rowsof[n]]
                if sp[0] < pc[2] and sp[1] > pc[0] and r < pc[3] and r + 5 > pc[1]: return True
            vc = s.vcol(st, n, nx)
            if vc and vc[0] < pc[2] and vc[2] > pc[0] and vc[1] < pc[3] and vc[3] > pc[1]: return True
        return False
    def m2ok(s, st, net, px):
        """new via of 'net' at px: its track/column must keep 4 lambda from every other net's m2"""
        rects = {}
        for n in s.nets:
            nx = px if n == net else None
            sp = s.span(st, n, nx); r = Y[s.rowsof[n]]
            rects[n] = ([(sp[0], r, sp[1], r + 5)] if sp else []) + ([s.vcol(st, n, nx)] if s.vcol(st, n, nx) else [])
        for a in rects[net]:
            for n, rs in rects.items():
                if n == net: continue
                for b in rs:
                    if a[0] < b[2] + 4 and b[0] < a[2] + 4 and a[1] < b[3] + 4 and b[1] < a[3] + 4: return False
        return True
    def viaok(s, st, net, px, py, extra=None):
        if px < s.xmin or px + 5 > s.xmax: return False
        if net not in ('S', 'Sbar') and (px < 2 or px + 5 > s.W - 2): return False          # data columns keep >=4 from the neighbour cell's columns
        if not s.m2ok(st, net, px): return False
        for c in s.polyx:
            if px < c + 2 and px + 5 > c: return False
        for (a, b, c, d) in st['padpoly'] + ([extra] if extra else []):
            if px < c and px + 5 > a and py < d and py + 5 > b: return False
        pcs = [(xc - 1, h + 1, xc + 3, h + 5) for xc, col in st['pads'].items() for h in col.values()]
        if extra: pcs.append((extra[0] + 2 - 1, extra[1] + 1, extra[0] + 2 + 3, extra[1] + 5))
        for pc in pcs:
            if s.pc_hits_track(st, pc, (net, px)): return False
        return s.free(st, net, px, py, px + 5, py + 5)
    def route(s, st, net, row, starts):
        py = Y[row]; dist = {}; pq = []; prev = {}
        for i, (nodes, pl) in enumerate(starts):
            for nd in nodes:
                if s.free(st, net, nd[0], nd[1], nd[0] + 3, nd[1] + 3):
                    dist[(nd, None)] = 0; heapq.heappush(pq, (0, nd, None, i)); prev[(nd, None)] = ('S', i)
        best = None
        while pq:
            d, nd, dr, i = heapq.heappop(pq)
            if dist.get((nd, dr), 1e9) < d: continue
            x, y = nd
            if py <= y <= py + 2:
                for px in range(x - 2, x + 1):
                    if px <= x and x + 3 <= px + 5 and s.viaok(st, net, px, py, (lambda pl: (pl[0] - 2, pl[2], pl[0] + 4, pl[2] + 6) if isinstance(pl, tuple) and len(pl) == 3 else None)(starts[i][1])): best = (nd, dr, ('via', px, py)); break
                if best: break
            cn = st['conn'][net]
            if cn and (any(all((cx, cy) in cn for cx in range(x, x + 3)) for cy in range(y, y + 3)) or any(all((cx, cy) in cn for cy in range(y, y + 3)) for cx in range(x, x + 3))):   # overlap must contain a full 3-long line (no 1-2 wide necks)
                best = (nd, dr, ('join',)); break
            for ndr, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
                nx, ny = x + dx, y + dy
                if nx < s.xmin or nx + 3 > s.xmax or ny < 11 or ny + 3 > 88: continue
                if not s.free(st, net, nx, ny, nx + 3, ny + 3): continue
                if dy == 0 and any(ny <= dd <= ny + 2 for dd in DEL): continue          # compaction deletes these rows: no horizontal runs there
                nd2 = d + 1 + (2 if dr is not None and dr != ndr else 0)
                if nd2 > 400: continue
                if dist.get(((nx, ny), ndr), 1e9) > nd2:
                    dist[((nx, ny), ndr)] = nd2; prev[((nx, ny), ndr)] = (nd, dr); heapq.heappush(pq, (nd2, (nx, ny), ndr, i))
        if not best: return None
        nd, dr, end = best; path = [nd]; k = (nd, dr)
        while True:
            p = prev[k]
            if p[0] == 'S': idx = p[1]; break
            path.append(p[0]); k = p
        path.reverse(); return path, starts[idx][1], end
    def commit(s, st, net, path, end, shs):
        for (x, y) in path: s.put(st, net, x, y, x + 3, y + 3); st['shapes'][net].append((x, y, x + 3, y + 3))
        cells = set()
        for (x, y) in path:
            for a in range(x, x + 3):
                for b in range(y, y + 3): cells.add((a, b))
        if end[0] == 'via':
            _, px, py = end; s.put(st, net, px, py, px + 5, py + 5); st['shapes'][net].append((px, py, px + 5, py + 5)); st['vias'].append((net, px, py))
            for a in range(px, px + 5):
                for b in range(py, py + 5): cells.add((a, b))
        for (a, b, c, d) in shs:
            for x in range(a, c):
                for y in range(b, d): cells.add((x, y))
        st['conn'][net] |= cells
    def sources(s, net):
        out = [('c', k, x, y) for k, (n, x, y) in s.cfg['cont'].items() if n == net]
        out += [('g', kind, xc) for (kind, xc), n in s.cfg['gate'].items() if n == net]
        return out
    def do(s, st, net, row, src):
        if src[0] == 'c':
            _, k, x, y = src; sh = (x, y, x + 4, y + 4)
            r = s.route(st, net, row, [([(x + a, y + b) for a in (0, 1) for b in (0, 1)], sh)])
            if not r: return False
            path, pl, end = r; s.commit(st, net, path, end, [sh]); return True
        _, kind, xc = src; col = st['pads'].get(xc, {}); starts = []
        for h in range(19, 72):
            if kind == 'N' and ('P' in col and col['P'] < h + 9 or h + 6 > 74): continue
            if kind == 'P' and ('N' in col and h < col['N'] + 9 or h < 20): continue
            if s.pc_hits_track(st, (xc - 1, h + 1, xc + 3, h + 5)): continue            # pc must not sit under any m2 track (m2 over pc = stacked contact)
            if not s.free(st, net, xc - 1, h + 1, xc + 3, h + 5): continue
            starts.append(([(xc - 1 + a, h + 1 + b) for a in (0, 1) for b in (0, 1)], (xc, kind, h)))
        r = s.route(st, net, row, starts)
        if not r: return False
        path, pl, end = r; xc, kind, h = pl; sh = (xc - 1, h + 1, xc + 3, h + 5)
        s.put(st, net, *sh); st['shapes'][net].append(sh); s.commit(st, net, path, end, [sh])
        st['pads'].setdefault(xc, {})[kind] = h; st['padpoly'].append((xc - 2, h, xc + 4, h + 6)); return True
def hunt(cell, W, T, seed):
    random.seed(seed); r = R(cell, W); nets = r.nets
    ALL = [(n, s) for n in nets for s in r.sources(n)]
    perms = list(itertools.permutations(range(5), len(nets))); t0 = time.time(); best = 0
    while time.time() - t0 < T:
        rows = dict(FORCE) if FORCE else {nets[i]: p for i, p in enumerate(random.choice(perms))}
        r.rowsof = dict(rows); order = ALL[:]; random.shuffle(order)
        for it in range(25):
            st = r.init(); k = 0; f = None
            for (n, src) in order:
                if not r.do(st, n, rows[n], src): f = (n, src); break
                k += 1
            best = max(best, k)
            if f is None:
                sol = dict(cell=cell, W=W, rows=rows, shapes=st['shapes'], vias=st['vias'], pads={str(a): b for a, b in st['pads'].items()})
                json.dump(sol, open(f'{cell}v_route_W{W}_s{seed}.json', 'w'), indent=0); print('FOUND', cell, W, rows, round(time.time() - t0)); return sol
            order.remove(f); order.insert(random.randint(0, 1), f)
    print('none', best); return None
DEL = (17, 18, 19, 77, 78, 79)
FORCE = {'Y': 0, 'S': 1, 'Sbar': 2, 'D1': 3, 'D0': 4}
if __name__ == '__main__':
    hunt(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]))
