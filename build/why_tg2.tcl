tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load tg2
select top cell
drc check
drc catchup
set w [drc listall why]
foreach {k v} $w { puts "WHY: $k"; foreach b $v { puts "  [lmap q $b {expr {$q}}]" } }
quit -noprompt
