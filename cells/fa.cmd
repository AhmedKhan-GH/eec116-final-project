| Full adder: all 8 input combinations (Cin B A counting 000 -> 111).
| Expected Sum = A xor B xor Cin, Cout = majority(A, B, Cin).
stepsize 20
h Vdd
l GND
ana A B Cin Sum Cout
l A
l B
l Cin
s
h A
l B
l Cin
s
l A
h B
l Cin
s
h A
h B
l Cin
s
l A
l B
h Cin
s
h A
l B
h Cin
s
l A
h B
h Cin
s
h A
h B
h Cin
s
