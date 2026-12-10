tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load nor8
select top cell
flatten nor8_f
load nor8_f
select top cell
puts "BB=[box values]"
save nor8_f
drc check
drc catchup
puts "DRC_TOTAL=[drc list count total]"
foreach e [drc listall why] {puts "E: $e"}
quit -noprompt
