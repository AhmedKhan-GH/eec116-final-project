# mysetup.cmd
#
# Sets simulation stepsize and analyzer signals so the main simulation file
# does not need to (in fact should not) be modified.

#--- Simulation stepsize. Modify to find the minimum cycle time of your design.
stepsize 3.18

# set input vectors
vector ina  in7 in6 in5 in4 in3 in2 in1 in0
vector clr clear

#--- set output vectors
vector acc      acc7 acc6 acc5 acc4 acc3 acc2 acc1 acc0
vector max      max7 max6 max5 max4 max3 max2 max1 max0
vector zer0     zero

#--- Open an analyzer window showing key signals (single wires only)
analyzer clk
analyzer in7 in6 in5 in4 in3 in2 in1 in0
analyzer clear
analyzer zero
analyzer acc7 acc6 acc5 acc4 acc3 acc2 acc1 acc0
analyzer max7 max6 max5 max4 max3 max2 max1 max0
