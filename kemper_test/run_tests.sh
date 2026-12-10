#!/bin/sh
# Run on a Kemper 2107 machine after the EEC 116 CAD setup (magic116 / ext2sim116 / irsim116 available).
#   sh run_tests.sh
cd "$(dirname "$0")"
cp dff_ours.sim dff_ours_backup.sim 2>/dev/null
echo "== 1) re-extract dff.mag with the course tools (checks our netlist against theirs)"
echo "extract all
quit -noprompt" > ext.tcl
magic116 -dnull -noconsole dff ext.tcl > ext.log 2>&1 || magic116 -dnull dff < ext.tcl > ext.log 2>&1
ext2sim116 dff.ext > ext2sim.log 2>&1 || ext2sim116 dff > ext2sim.log 2>&1
if [ -f dff.sim ]; then echo "   devices in course-extracted dff.sim: $(grep -c '^[np] ' dff.sim) (expect 24)"; fi
echo "== 2) irsim116: single DFF and two DFFs in series, course 1clk pattern"
for t in single_100 single_10 single_5 chain_100 chain_10 chain_5; do
  sim=dff.sim; case $t in chain*) sim=chain.sim;; esac
  irsim116 $sim -$t.cmd > $t.out 2>&1 < /dev/null
  python3 check.py $t
done
echo "== irsim116 parameter file in use:"; grep -i -m3 -E "prm|\.prm" single_100.out; which irsim116; cat "$(which irsim116)" 2>/dev/null | head -20
