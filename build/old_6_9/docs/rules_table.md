# Rules table (all rows verified by `P/build/run_checks.py`; tech SCN6M_DEEP.09.tech27)

| rule | inv | inv2 | tg | tg2 | nand2 |
|---|---|---|---|---|---|
| Cell size W x H (lambda) | 30 x 99 | 40 x 99 | 30 x 99 | 50 x 99 | 40 x 99 |
| Cell size (um) | 2.70 x 8.91 | 3.60 x 8.91 | 2.70 x 8.91 | 4.50 x 8.91 | 3.60 x 8.91 |
| Transistors (N+P), extracted | 1+1=2 | 2+2=4 | 1+1=2 | 2+2=4 | 2+2=4 |
| **DRC (course tech)** |  |  |  |  |  |
| single cell | 0 errors | 0 errors | 0 errors | 0 errors | 0 errors |
| abutted pair | 0 errors | 0 errors | 0 errors | 0 errors | 0 errors |
| 2-high stack, flipped above (shared Vdd) | 0 errors | 0 errors | 0 errors | 0 errors | 0 errors |
| 2-high stack, flipped below (shared GND) | 0 errors | 0 errors | 0 errors | 0 errors | 0 errors |
| 2x3 array with flipped middle row | 0 errors | 0 errors | 0 errors | 0 errors | 0 errors |
| **Special Nanometer rules** |  |  |  |  |  |
| poly width 2 / vertical only / 10-lambda pitch, long-edge spacing 8 (single) | PASS | PASS | PASS | PASS | PASS |
| same, abutted pair | PASS | PASS | PASS | PASS | PASS |
| same, flipped stack | PASS | PASS | PASS | PASS | PASS |
| same, 2x3 array | PASS | PASS | PASS | PASS | PASS |
| functional poly has poly 8 away both sides, whole length (dummies) | PASS | PASS | PASS | PASS | PASS |
| poly <= 100 beyond metal->poly transition (longest piece 83) | PASS | PASS | PASS | PASS | PASS |
| pad-reduced local spacing (DRC-legal, flagged) | [6] lambda | [6] lambda | [6] lambda | [4, 6] lambda | [6] lambda |
| nwell around all PMOS, pwell around all NMOS | PASS | PASS | PASS | PASS | PASS |
| nwell taps present / needed (squares) | 2 / 1 (1.45) | 2 / 1 (1.79) | 2 / 1 (1.45) | 2 / 1 (2.14) | 2 / 1 (1.79) |
| pwell taps present / needed (squares) | 2 / 1 (1.86) | 2 / 1 (1.5) | 2 / 1 (1.86) | 2 / 1 (1.26) | 2 / 1 (1.5) |
| taps tied to Vdd / GND rails | PASS | PASS | PASS | PASS | PASS |
| cell width multiple of 10, abutment poly gap 8 | PASS | PASS | PASS | PASS | PASS |
| **Project rules** |  |  |  |  |  |
| static CMOS (TG only where allowed) | PASS (inv/inv2/nand2 static; tg/tg2 are the allowed TG cells) | PASS (inv/inv2/nand2 static; tg/tg2 are the allowed TG cells) | PASS (inv/inv2/nand2 static; tg/tg2 are the allowed TG cells) | PASS (inv/inv2/nand2 static; tg/tg2 are the allowed TG cells) | PASS (inv/inv2/nand2 static; tg/tg2 are the allowed TG cells) |
| minimum transistor length L=2, W N=6/P=9 (extracted) | PASS | PASS | PASS | PASS | PASS |
| Vdd/GND wires >= 8 lambda (rails 8 wide) | PASS (8) | PASS (8) | PASS (8) | PASS (8) | PASS (8) |
| extracted netlist = intended netlist | PASS | PASS | PASS | PASS | PASS |
| irsim (steps passed) | 3/3 | 4/4 | 7/7 | 18/18 | 4/4 |
