tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load drv_in
drc check
drc catchup
set r [drc listall why]
foreach {w boxes} $r { puts "WHY: $w :: [llength $boxes] :: [lrange $boxes 0 2]" }
quit -noprompt
