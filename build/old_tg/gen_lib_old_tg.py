# stage-1 tg (50 lambda) and tg2 (90 lambda) generator functions, kept for reference (they used Cell/TRK/POLY_Y from gen_lib.py)
def tg():
    c = Cell('tg', 50)
    for x in (0, 20, 40): c.dummy(x)
    c.gate(10, POLY_Y[0], TRK[3] + 6)                       # NMOS gate (S) column
    c.gate(30, TRK[0], POLY_Y[1])                           # PMOS gate (Sbar) column
    c.ndiff(3, 19); c.pdiff(23, 39)
    c.ncon(4); c.vert(3, 6, 12, TRK[1] + 5); c.via('A', 3, 1)
    c.pcon(34); c.vert(36, 39, TRK[1], 84); c.via('A', 35, 1)
    c.ncon(14); c.vert(16, 19, 12, TRK[2] + 5); c.via('Y', 15, 2)
    c.pcon(24); c.vert(23, 26, TRK[2], 84); c.R('m1', 15, TRK[2] + 1, 27, TRK[2] + 5)
    c.pad(10, 3, stub_to=(14, 19)); c.via('S', 14, 3)
    c.pad(30, 0, stub_to=(23, 28)); c.via('Sbar', 23, 0)
    for n in ('A', 'S', 'Sbar'): c.pin(n, 'L')
    c.pin('Y', 'R'); c.finish(taps_for(50)); return c

def tg2():
    c = Cell('tg2', 90)
    for x in (0, 20, 40, 60, 80): c.dummy(x)
    c.gate(10, POLY_Y[0], TRK[2] + 6); c.gate(30, POLY_Y[0], TRK[1] + 6)
    c.gate(50, TRK[2], POLY_Y[1]); c.gate(70, TRK[1], POLY_Y[1])
    c.ndiff(3, 19); c.ndiff(23, 39); c.pdiff(43, 59); c.pdiff(63, 79)
    c.ncon(4); c.vert(3, 6, 12, TRK[3] + 5); c.via('D0', 3, 3)
    c.pcon(74); c.vert(76, 79, TRK[3], 84); c.via('D0', 75, 3)
    c.ncon(34); c.vert(36, 39, 12, TRK[4] + 5); c.via('D1', 35, 4)
    c.pcon(44); c.vert(43, 46, TRK[4], 84); c.via('D1', 43, 4)
    c.ncon(14); c.vert(16, 19, 12, TRK[0] + 5); c.ncon(24); c.vert(23, 26, 12, TRK[0] + 5)
    c.m1row(15, 27, 0); c.via('Y', 15, 0)
    c.pcon(54); c.vert(56, 59, TRK[0], 84); c.pcon(64); c.vert(63, 66, TRK[0], 84)
    c.m1row(55, 67, 0); c.via('Y', 55, 0)
    c.pad(10, 2, stub_to=(14, 19)); c.via('Sbar', 14, 2); c.pad(30, 1, stub_to=(23, 28)); c.via('S', 23, 1)
    c.pad(50, 2, stub_to=(43, 48)); c.via('Sbar', 43, 2); c.pad(70, 1, stub_to=(74, 79)); c.via('S', 74, 1)
    for n in ('D0', 'D1', 'S', 'Sbar'): c.pin(n, 'L')
    c.pin('Y', 'R'); c.finish(taps_for(90)); return c
