# mysetup.cmd
#
# version 1.0
#
# Sets simulation stepsize and analyzer signals so the main simulation file 
# does not need to (in fact should not) be modified.
#
# Feel free to edit as you like however it should contain only "stepsize",
# "vector", and "analyzer" commands.
#
# 2026/11/24  Written (BB)
# 2026/12/03  Modified (DL)


#--- Simulation stepsize. Modify to find the minimum cycle time of your design.
stepsize 100


# set input vectors
vector ina  in7 in6 in5 in4 in3 in2 in1 in0 
vector clr clear

#--- set output vectors
vector acc      acc7 acc6 acc5 acc4 acc3 acc2 acc1 acc0
vector max      max7 max6 max5 max4 max3 max2 max1 max0
vector zer0     zero

#--- Open an analyzer window showing key signals
analyzer clk
# analyzer in in_r 
analyzer ina clr

analyzer clear clear_r clear_r_b
analyzer zer0
analyzer acc
analyzer max
# analyzer zero_c max_c acc_c

