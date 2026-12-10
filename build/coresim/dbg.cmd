h Vdd
l GND
stepsize 100
vector ina  in7 in6 in5 in4 in3 in2 in1 in0
setvector ina 00000000
h clear
@ 1clk.cmd
@ 1clk.cmd
l clear
setvector ina 00000011
@ 1clk.cmd
d clear_r clear_r_b sign zero_r/D zero in0_r/Q in1_r/Q add0/Sum add1/Sum acc0_r/D acc1_r/D max0_r/D max1_r/D acc0 acc1 max0 max1
@ 1clk.cmd
d clear_r clear_r_b sign zero_r/D zero in0_r/Q add0/Sum add1/Sum acc0_r/D acc1_r/D max0_r/D max1_r/D acc0 acc1 max0 max1
