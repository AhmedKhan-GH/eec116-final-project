tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load mux
select top cell
flatten mux_f
load mux_f
select top cell
puts "BB=[box values]"
save mux_f
drc check
drc catchup
puts "DRC_TOTAL=[drc list count total]"
foreach e [drc listall why] {puts "E: $e"}
quit -noprompt
