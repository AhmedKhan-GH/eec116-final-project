"""top.mag: chip + a large labelled m6 piece on every signal pad + one ninepF.mag on every output pad,
VddCore/VddIo shorted (label Vdd) and GndCore/GndIo shorted (label GND) with m6.  Run make_chip.py first."""
import os, sys, shutil
B = os.path.dirname(os.path.abspath(__file__)); os.chdir(B); sys.path.insert(0, B)
from chip_plan import *
import make_drv as M
from make_pads import save

shutil.copy('../spec/lib/ninepF.mag', 'ninepF.mag')
L_ = M.L(); R = L_.R; uses = [('chip', 'chip', (1, 0, 0, 0, 1, 0))]
EXT, PW = 700, 600                 # m6 piece: reaches EXT beyond the chip edge, PW wide, overlapping the pad by 300
NF_LEN, NF_W, NF_TY = 3774, 797, 463      # ninepF: x -52..3722, y 60..857, terminal (m6) at x -52..11, y 429..497
DEEP = NF_LEN + 400                       # second rank of loads (adjacent pads alternate ranks)

def piece(side, idx, name):
    if side in 'BT':
        x = D + idx * PITCH + PITCH // 2
        if side == 'B': R('m6', x - PW // 2, -EXT, x + PW // 2, 300); L_.lab.append((name, x, -EXT // 2, 'm6'))
        else: R('m6', x - PW // 2, CH - 300, x + PW // 2, CH + EXT); L_.lab.append((name, x, CH + EXT // 2, 'm6'))
        return x
    y = D + idx * PITCH + PITCH // 2
    if side == 'L': R('m6', -EXT, y - PW // 2, 300, y + PW // 2); L_.lab.append((name, -EXT // 2, y, 'm6'))
    else: R('m6', CW - 300, y - PW // 2, CW + EXT, y + PW // 2); L_.lab.append((name, CW + EXT // 2, y, 'm6'))
    return y

k = 0
for side, slots in (('B', BOTTOM), ('T', TOP), ('L', LEFT), ('R', RIGHT)):
    for i, n in enumerate(slots):
        if not (n in OUTS or n in INS): continue
        c = piece(side, i, n)
        if n not in OUTS: continue
        far = DEEP if i % 2 == 0 else 0                      # neighbours alternate between two ranks
        if side == 'B':      # rotate clockwise: (x, y) -> (y + cx, -x + fy); terminal ends up on top
            fy = -EXT - 40 - far
            if far: R('m6', c - 30, fy + 10, c + 30, -EXT + 10)
            uses.append(('ninepF', f'nf{k}', (0, 1, c - NF_TY, -1, 0, fy)))
        elif side == 'L':    # mirror x: terminal on the right end
            fx = -EXT - 40 - far
            if far: R('m6', fx + 10, c - 30, -EXT + 10, c + 30)
            uses.append(('ninepF', f'nf{k}', (-1, 0, fx, 0, 1, c - NF_TY)))
        else:                # right side: as drawn, terminal on the left end
            fx = CW + EXT + 40 + far
            if far: R('m6', CW + EXT - 10, c - 30, fx - 10, c + 30)
            uses.append(('ninepF', f'nf{k}', (1, 0, fx, 0, 1, c - NF_TY)))
        k += 1
# power: VddCore + VddIo (left slots 9, 10) -> Vdd ; GndCore + GndIo (left slots 7, 8) -> GND
for (a, b, name) in ((9, 10, 'Vdd'), (7, 8, 'GND')):
    assert {LEFT[a], LEFT[b]} == ({'VddIo', 'VddCore'} if name == 'Vdd' else {'GndIo', 'GndCore'})
    y1, y2 = D + a * PITCH + 78, D + b * PITCH + PITCH - 78
    R('m6', -EXT, y1, 300, y2); L_.lab.append((name, -EXT // 2, (y1 + y2) // 2, 'm6'))
save(L_, 'top', uses)
print('top: loads', k)
