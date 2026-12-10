"""chip.mag / top.mag plan: every dimension in lambda (0.09 um).
A pad cell is drawn for the bottom edge: pad at y = 0 (chip edge), core side at y = D.
Top-edge cells are the same cells mirrored in y (poly stays vertical); left/right edges hold only
power pads (no transistors), so they may be rotated."""
UM = 1 / 0.09
PAD, GLASS, PITCH = 622, 512, 778          # 56 um pad, 46 um glass, 70 um pitch
GAP_PAD = 334                              # 30 um pad -> pad circuit
GAP_RING = 112                             # 10 um pad circuit -> nearest ring
RING, RGAP = 334, 111                     # 30 um rings, 10 um between rings
HC = 700                                   # pad-circuit band
Y_CIR = PAD + GAP_PAD                      # 956
Y_RING0 = Y_CIR + HC + GAP_RING            # 1768
RINGS = ['VddIo', 'GndIo', 'VddCore', 'GndCore']          # outside -> inside
RY = {n: Y_RING0 + i * (RING + RGAP) for i, n in enumerate(RINGS)}
D = RY['GndCore'] + RING                   # pad cell depth = 3164
STRAP = 120                                # power-grid straps (>= 10 um = 112)

# slots: bottom/top left -> right, left/right bottom -> top.  12 per side, signal pads on all four sides
# (side pad cells rotate only their metal; the driver inside stays upright so all poly stays vertical)
BOTTOM = ['VddIo', 'acc0', 'acc1', 'acc2', 'acc3', 'acc4', 'acc5', 'acc6', 'acc7', 'zero', 'clk', 'GndIo']
TOP = ['GndIo', 'in0', 'in1', 'in2', 'in3', 'VddIo', 'in4', 'in5', 'in6', 'in7', 'clear', 'GndCore']
LEFT = ['GndIo', 'max0', 'max1', 'VddIo', 'max2', 'max3', 'VddCore', 'GndCore', 'GndIo', 'VddIo', 'VddCore', 'GndIo']
RIGHT = ['GndIo', 'max7', 'max6', 'VddIo', 'max5', 'max4', 'VddCore', 'GndCore', 'VddIo', 'GndIo', 'VddIo', 'gap']
NX, NY = len(BOTTOM), len(LEFT)
CW, CH = 2 * D + NX * PITCH, 2 * D + NY * PITCH            # chip size
OUTS = [s for s in BOTTOM + LEFT + RIGHT if s[:3] in ('acc', 'max') or s == 'zero']
INS = [s for s in TOP if s.startswith('in') or s == 'clear'] + ['clk']
POWER = {k: sum(s == k for s in TOP + BOTTOM + LEFT + RIGHT) for k in RINGS}

# core placement: the VddCore strap runs between the two VddCore side pads (slot 6) at core y 540..660
CORE_W, CORE_H = 1530, 1116
VSTRAP_Y = D + 6 * PITCH + PITCH // 2 - STRAP // 2          # chip y of the VddCore strap
CORE_X = D + NX * PITCH // 2 - CORE_W // 2
CORE_Y = VSTRAP_Y - 540
GSTRAP_Y = CORE_Y + 850                                       # GndCore strap at core y 850..970

if __name__ == '__main__':
    print('D', D, 'chip', CW, 'x', CH, f'= {CW/UM:.0f} x {CH/UM:.0f} um')
    print('power pads', POWER, 'ins', len(INS), 'outs', len(OUTS))
    print('core at', CORE_X, CORE_Y, 'straps', VSTRAP_Y, GSTRAP_Y)
