tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load pad_out_side
select top cell
drc check
drc catchup
set n [drc list count total]
puts "N=$n"
for {set i 0} {$i < $n && $i < 20} {incr i} { drc find; puts "BOX: [box values] :: [drc why]" }
quit -noprompt
