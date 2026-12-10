#!/bin/bash
# diag116.sh: collect everything needed to debug irsim116 on a lab machine into ~/diag116.txt
#   bash diag116.sh [folder with top.sim, tbtest.cmd, 1clk.cmd, mysetup.cmd]
# With no folder: uses the current folder if it has top.sim, else ~/practice, ~/Desktop/practice, else the newest
# top.sim found under your home folder that has tbtest.cmd next to it.
# Runs the test three ways in scratch copies (your folder is not changed). Each run is killed after 5 minutes.
ok(){ [ -f "$1/top.sim" ] && [ -f "$1/tbtest.cmd" ]; }
if [ -n "$1" ]; then D=$1
elif ok .; then D=.
elif ok "$HOME/practice"; then D=$HOME/practice
elif ok "$HOME/Desktop/practice"; then D=$HOME/Desktop/practice
else D=$(find "$HOME" -maxdepth 4 -name top.sim -not -path "*/diag116_runs/*" -printf '%T@ %h\n' 2>/dev/null | sort -rn | while read -r _ d; do ok "$d" && { echo "$d"; break; }; done)
fi
[ -n "$D" ] && ok "$D" || { echo "No folder with top.sim and tbtest.cmd found. Run: bash diag116.sh /path/to/folder"; exit 1; }
D=$(cd "$D" && pwd); echo "Testing folder: $D"
OUT=$HOME/diag116.txt
W=$HOME/diag116_runs; rm -rf "$W"; mkdir -p "$W"
exec > >(tee "$OUT") 2>&1
sec(){ echo; echo "==== $*"; }

sec "machine";  hostname; date; uname -r; echo "SHELL=$SHELL  login shell: $(getent passwd $USER | cut -d: -f7)"
sec "commands"
for t in magic116 ext2sim116 irsim116 irsim magic; do
  echo "-- $t"; type -a $t 2>&1 | head -3
  p=$(type -P $t); [ -n "$p" ] && { file -L "$p" | cut -c1-120; head -c 2000 "$p" | grep -aq '^#!' && { echo "   (script:)"; sed -n 1,40p "$p" | sed 's/^/   | /'; }; }
done
sec "tcsh view";  tcsh -c 'which magic116 ext2sim116 irsim116' 2>&1
sec "~/.cshrc116 (from fix116.sh)"; cat ~/.cshrc116 2>&1 | head -20
sec "~/.cshrc tail"; tail -5 ~/.cshrc 2>&1
sec "rc files"; ls -la ~/.irsimrc ~/.tkconrc ~/.magicrc ~/.Xdefaults 2>&1
sec "PATH"; echo "$PATH" | tr ':' '\n'
sec "folder $D"; ls -la "$D" | head -40
sec "top.sim head"; head -3 "$D/top.sim"; echo "lines: $(wc -l < "$D/top.sim")  n: $(grep -c '^n ' "$D/top.sim")  p: $(grep -c '^p ' "$D/top.sim")"
sec "tbtest.cmd head"; grep -v '^#' "$D/tbtest.cmd" | grep -v '^$' | head -8
sec "mysetup.cmd"; grep -v '^#' "$D/mysetup.cmd" | grep -v '^$'

# run helper: copy inputs, write a wrapper cmd file that logs output, run with a 5 min limit
run(){ name=$1; shift; R=$W/$name; mkdir -p "$R"; cp "$D"/top.sim "$D"/tbtest.cmd "$D"/1clk.cmd "$D"/mysetup.cmd "$R"/
  [ "$NOAN" = 1 ] && sed -i '/^analyzer/d' "$R/mysetup.cmd"
  printf 'logfile irsim.log\n@ tbtest.cmd\nlogfile\nexit\n' > "$R/run.cmd"
  sec "RUN $name: $*"
  ( cd "$R" && timeout 300 "$@" > term.log 2>&1 < /dev/null; echo "exit code $?" >> term.log )
  echo "-- terminal output (last 25 lines)"; tail -25 "$R/term.log"
  [ -f "$R/irsim.log" ] && { echo "-- irsim log: $(wc -l < "$R/irsim.log") lines, asserts failed: $(grep -ci 'assert.*fail\|failed' "$R/irsim.log"), pending: $(grep -ci 'pending' "$R/irsim.log")"
    grep -iE 'assert|fail|pending|error|bare word|invalid' "$R/irsim.log" | head -15; echo "-- irsim log tail"; tail -8 "$R/irsim.log"; }
}
NOAN=1 run A_irsim116_noanalyzer irsim116 top.sim -run.cmd
NOAN=0 run B_irsim116_analyzer   irsim116 top.sim -run.cmd
P=$(type -P irsim); PRM=$(ls /software/magic/116/*.prm /opt/magic/*/*.prm /usr/local/lib/irsim/*.prm 2>/dev/null | head -3)
sec "prm files found"; echo "$PRM"
[ -n "$P" ] && NOAN=1 run C_plain_irsim_noanalyzer irsim top.sim -run.cmd

sec "core dumps / crash lines"; grep -ilE 'segmentation|core dumped' "$W"/*/term.log 2>/dev/null
echo; echo "DONE. Report: $OUT   (runs in $W)"
