# Master test script for 116 final project, Fall 2026
#
# Version 1.2
# 
# An *original* copy of this file will be used for your checkoff!
# This testbench is for testing the top-level (top.mag) final project chip.
#
# 2026/12/03        Written (DL) 
# 2026/12/05        Fix zer0 assert values (DC)
# 2026/12/05 16:55  Update 0d numbers to binary (DC)


#--- Some setup commands
h Vdd
l GND

#--- Your setup commands to set stepsize and analyzer
@ mysetup.cmd

#--- Clear out pipeline with zeros and clear stored values 
setvector   ina     00000000
setvector   clr     1
@ 1clk.cmd
@ 1clk.cmd
setvector   clr     1

#--- START TESTING --------------------------#

assert      acc     00000000
assert      max     00000000
d clk clear clear_r in0 in1 zero nor8/Y acc0 acc1 max0 max1 clkdrv/Y
setvector ina 00000011
setvector clr 0
@ 1clk.cmd
d clk clear clear_r zero nor8/Y acc0 acc1 add0/Sum acc0_r/D max0 max1 clkdrv/Y
setvector ina 00000000
setvector clr 1
@ 1clk.cmd
d clk clear clear_r zero nor8/Y acc0 acc1 add0/Sum acc0_r/D max0 max1 clkdrv/Y
