tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load inv
box 0 8 2 91; paint poly
box 20 8 22 91; paint poly
box 10 8 12 91; paint poly
box 3 11 19 17; paint ndiff
box 3 79 19 88; paint pdiff
box 4 12 8 16; paint ndc
box 4 8 8 16; paint m1
box 4 83 8 87; paint pdc
box 4 83 8 91; paint m1
box 8 45 14 51; paint poly
box 9 46 13 50; paint pc
box 3 46 13 50; paint m1
box 3 45 8 50; paint m1
box 3 45 8 50; paint m2c
box 14 12 18 16; paint ndc
box 14 12 18 16; paint m1
box 14 80 18 84; paint pdc
box 14 80 18 84; paint m1
box 16 12 19 84; paint m1
box 15 54 20 59; paint m1
box 15 54 20 59; paint m2c
box 0 45 8 50; paint m2
box 15 54 30 59; paint m2
box 0 0 30 8; paint m1
box 0 91 30 99; paint m1
box 3 2 7 6; paint psc
box 3 93 7 97; paint nsc
box 23 2 27 6; paint psc
box 23 93 27 97; paint nsc
box -6 73 36 102; paint nwell
box -6 -5 36 73; paint pwell
box 1 47 1 47; label A c m2
box 29 56 29 56; label Y c m2
box 1 4 1 4; label GND c m1
box 1 95 1 95; label Vdd c m1
box 0 0 0 0
save inv
drc check
drc catchup
puts "DRC_TOTAL=[drc list count total]"
puts "ALL: [drc listall count]"
drc find
puts "BOX [box values]"
puts "WHY [drc listall why]"
quit -noprompt
