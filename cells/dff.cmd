| Safest DFF: positive edge.  Pattern per cycle: clock low, then high.  D changes on the falling edge (course
| convention) and, in cycles 4-6, again while the clock is high (the FF->FF case) to show the slave holds.
stepsize 20
h Vdd
l GND
ana CLK D Q Qb
l CLK
l D
s
h CLK
s
| D = 1, captured on the rising edge
h D
l CLK
s
h CLK
s
| D = 0
l D
l CLK
s
h CLK
s
| D -> 1 while clock high: Q must hold 0 until the next rising edge
h D
s
l CLK
s
h CLK
s
| D -> 0 while clock high: Q must hold 1
l D
s
l CLK
s
h CLK
s
| D -> 1 while clock high again
h D
s
l CLK
s
h CLK
s
| D stays 1: no change
l CLK
s
h CLK
s
