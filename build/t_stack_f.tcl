tech load "/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/build/SCN6M_DEEP.09.tech27"
snap lambda
load t_stack
select top cell
flatten t_stack_f
load t_stack_f
drc check
drc catchup
puts "N=[drc list count total]"
foreach {w b} [drc listall why] {puts "WHY $w :: [lrange $b 0 2]"}
quit -noprompt
