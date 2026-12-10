tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load t_stack
drc check
drc catchup
set r [drc listall why]
foreach {w boxes} $r { puts "WHY: $w :: [lrange $boxes 0 3]" }
quit -noprompt
