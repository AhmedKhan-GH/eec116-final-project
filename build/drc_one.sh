#!/bin/bash
# usage: drc_one.sh cell  -> generates, runs magic DRC and prints violations
c=$1; rm -f $c.mag
cat ${c}_gen.tcl | sed '$d' > ${c}_run.tcl
cat >> ${c}_run.tcl <<EOT
drc check
drc catchup
puts "DRC_TOTAL=[drc list count total]"
puts "ALL: [drc listall count]"
drc find
puts "BOX [box values]"
puts "WHY [drc listall why]"
quit -noprompt
EOT
timeout 300 magic -dnull -noconsole ${c}_run.tcl 2>&1 | grep -E "DRC_TOTAL|BOX" | head -40
