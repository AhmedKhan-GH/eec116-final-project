tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load inv2
box 0 8 2 91; paint poly
box 30 8 32 91; paint poly
box 10 8 12 91; paint poly
box 20 8 22 91; paint poly
box 3 11 29 17; paint ndiff
box 3 79 29 88; paint pdiff
box 4 12 8 16; paint ndc
box 4 12 8 16; paint m1
box 4 80 8 84; paint pdc
box 4 80 8 84; paint m1
box 3 12 6 84; paint m1
box 14 12 18 16; paint ndc
box 14 8 18 16; paint m1
box 14 83 18 87; paint pdc
box 14 83 18 91; paint m1
box 24 12 28 16; paint ndc
box 24 12 28 16; paint m1
box 24 80 28 84; paint pdc
box 24 80 28 84; paint m1
box 26 12 29 84; paint m1
box 8 27 14 33; paint poly
box 9 28 13 32; paint pc
box 9 28 19 32; paint m1
box 14 27 19 32; paint m1
box 14 27 19 32; paint m2c
box 18 36 24 42; paint poly
box 19 37 23 41; paint pc
box 14 37 23 41; paint m1
box 14 36 19 41; paint m1
box 14 36 19 41; paint m2c
box 4 45 9 50; paint m1
box 4 45 9 50; paint m2c
box 25 54 30 59; paint m1
box 25 54 30 59; paint m2c
box 0 27 19 32; paint m2
box 0 36 19 41; paint m2
box 4 45 40 50; paint m2
box 25 54 40 59; paint m2
box 0 0 40 8; paint m1
box 0 91 40 99; paint m1
box 3 2 7 6; paint psc
box 3 93 7 97; paint nsc
box 33 2 37 6; paint psc
box 33 93 37 97; paint nsc
box -6 73 46 102; paint nwell
box -6 -5 46 73; paint pwell
box 1 29 1 29; label A c m2
box 1 38 1 38; label B c m2
box 39 47 39 47; label Abar c m2
box 39 56 39 56; label Bbar c m2
box 1 4 1 4; label GND c m1
box 1 95 1 95; label Vdd c m1
box 0 0 0 0
save inv2
drc check
drc catchup
puts "DRC_TOTAL=[drc list count total]"
puts "ALL: [drc listall count]"
drc find
puts "BOX [box values]"
puts "WHY [drc listall why]"
quit -noprompt
