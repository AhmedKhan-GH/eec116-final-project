tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load tg2
box 0 8 2 91; paint poly
box 20 8 22 91; paint poly
box 40 8 42 91; paint poly
box 60 8 62 91; paint poly
box 80 8 82 91; paint poly
box 10 8 12 51; paint poly
box 30 8 32 42; paint poly
box 50 45 52 91; paint poly
box 70 36 72 91; paint poly
box 3 11 19 17; paint ndiff
box 23 11 39 17; paint ndiff
box 43 79 59 88; paint pdiff
box 63 79 79 88; paint pdiff
box 4 12 8 16; paint ndc
box 4 12 8 16; paint m1
box 3 12 6 59; paint m1
box 3 54 8 59; paint m1
box 3 54 8 59; paint m2c
box 74 80 78 84; paint pdc
box 74 80 78 84; paint m1
box 76 54 79 84; paint m1
box 75 54 80 59; paint m1
box 75 54 80 59; paint m2c
box 34 12 38 16; paint ndc
box 34 12 38 16; paint m1
box 36 12 39 68; paint m1
box 35 63 40 68; paint m1
box 35 63 40 68; paint m2c
box 44 80 48 84; paint pdc
box 44 80 48 84; paint m1
box 43 63 46 84; paint m1
box 43 63 48 68; paint m1
box 43 63 48 68; paint m2c
box 14 12 18 16; paint ndc
box 14 12 18 16; paint m1
box 16 12 19 32; paint m1
box 24 12 28 16; paint ndc
box 24 12 28 16; paint m1
box 23 12 26 32; paint m1
box 15 28 27 32; paint m1
box 15 27 20 32; paint m1
box 15 27 20 32; paint m2c
box 54 80 58 84; paint pdc
box 54 80 58 84; paint m1
box 56 27 59 84; paint m1
box 64 80 68 84; paint pdc
box 64 80 68 84; paint m1
box 63 27 66 84; paint m1
box 55 28 67 32; paint m1
box 55 27 60 32; paint m1
box 55 27 60 32; paint m2c
box 8 45 14 51; paint poly
box 9 46 13 50; paint pc
box 9 46 19 50; paint m1
box 14 45 19 50; paint m1
box 14 45 19 50; paint m2c
box 28 36 34 42; paint poly
box 29 37 33 41; paint pc
box 23 37 33 41; paint m1
box 23 36 28 41; paint m1
box 23 36 28 41; paint m2c
box 48 45 54 51; paint poly
box 49 46 53 50; paint pc
box 43 46 53 50; paint m1
box 43 45 48 50; paint m1
box 43 45 48 50; paint m2c
box 68 36 74 42; paint poly
box 69 37 73 41; paint pc
box 69 37 79 41; paint m1
box 74 36 79 41; paint m1
box 74 36 79 41; paint m2c
box 0 54 80 59; paint m2
box 0 63 48 68; paint m2
box 15 27 90 32; paint m2
box 0 45 48 50; paint m2
box 0 36 79 41; paint m2
box 0 0 90 8; paint m1
box 0 91 90 99; paint m1
box 3 2 7 6; paint psc
box 3 93 7 97; paint nsc
box 43 2 47 6; paint psc
box 43 93 47 97; paint nsc
box 83 2 87 6; paint psc
box 83 93 87 97; paint nsc
box -6 73 96 102; paint nwell
box -6 -5 96 73; paint pwell
box 1 56 1 56; label D0 c m2
box 1 65 1 65; label D1 c m2
box 1 38 1 38; label S c m2
box 1 47 1 47; label Sbar c m2
box 89 29 89 29; label Y c m2
box 1 4 1 4; label GND c m1
box 1 95 1 95; label Vdd c m1
box 0 0 0 0
save tg2
drc check
drc catchup
puts "DRC_TOTAL=[drc list count total]"
puts "ALL: [drc listall count]"
drc find
puts "BOX [box values]"
puts "WHY [drc listall why]"
quit -noprompt
