tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load core
select top cell
expand
drc check
drc catchup
puts "N=[drc list count total]"
foreach e [drc listall why] {puts "E: $e"}
puts "C=[drc listall count]"
quit -noprompt
