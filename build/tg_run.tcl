tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load tg
box 0 8 2 91; paint poly
box 20 8 22 91; paint poly
box 40 8 42 91; paint poly
box 10 8 12 60; paint poly
box 30 27 32 91; paint poly
box 3 11 19 17; paint ndiff
box 23 79 39 88; paint pdiff
box 4 12 8 16; paint ndc
box 4 12 8 16; paint m1
box 3 12 6 41; paint m1
box 3 36 8 41; paint m1
box 3 36 8 41; paint m2c
box 34 80 38 84; paint pdc
box 34 80 38 84; paint m1
box 36 36 39 84; paint m1
box 35 36 40 41; paint m1
box 35 36 40 41; paint m2c
box 14 12 18 16; paint ndc
box 14 12 18 16; paint m1
box 16 12 19 50; paint m1
box 15 45 20 50; paint m1
box 15 45 20 50; paint m2c
box 24 80 28 84; paint pdc
box 24 80 28 84; paint m1
box 23 45 26 84; paint m1
box 15 46 27 50; paint m1
box 8 54 14 60; paint poly
box 9 55 13 59; paint pc
box 9 55 19 59; paint m1
box 14 54 19 59; paint m1
box 14 54 19 59; paint m2c
box 28 27 34 33; paint poly
box 29 28 33 32; paint pc
box 23 28 33 32; paint m1
box 23 27 28 32; paint m1
box 23 27 28 32; paint m2c
box 0 36 40 41; paint m2
box 15 45 50 50; paint m2
box 0 54 19 59; paint m2
box 0 27 28 32; paint m2
box 0 0 50 8; paint m1
box 0 91 50 99; paint m1
box 3 2 7 6; paint psc
box 3 93 7 97; paint nsc
box 43 2 47 6; paint psc
box 43 93 47 97; paint nsc
box -6 73 56 102; paint nwell
box -6 -5 56 73; paint pwell
box 1 38 1 38; label A c m2
box 1 56 1 56; label S c m2
box 1 29 1 29; label Sbar c m2
box 49 47 49 47; label Y c m2
box 1 4 1 4; label GND c m1
box 1 95 1 95; label Vdd c m1
box 0 0 0 0
save tg
drc check
drc catchup
puts "DRC_TOTAL=[drc list count total]"
puts "ALL: [drc listall count]"
drc find
puts "BOX [box values]"
puts "WHY [drc listall why]"
quit -noprompt
