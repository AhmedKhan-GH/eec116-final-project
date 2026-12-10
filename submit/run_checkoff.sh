#!/usr/bin/env bash
# Runs the TA's checkoff sequence on the submission zip and prints PASS or FAIL.
#
#   ./run_checkoff.sh                 # stepsize from the zip's mysetup.cmd
#   ./run_checkoff.sh 3.20            # same run, stepsize 3.20 (the zip is not changed)
#   ./run_checkoff.sh 3.20 other.zip  # a different zip
#
# Course workstation: works as is (magic116, ext2sim116, irsim116).
# Put fresh course copies of tbtest.cmd and 1clk.cmd next to this script, or set COURSE=/dir/with/them.
#
# Optional settings (environment variables):
#   COURSE=dir      folder holding the course tbtest.cmd and 1clk.cmd (default: this folder, then ../spec)
#   NOGUI=1         drop the analyzer lines so no windows open
#   MAGIC, EXT2SIM, IRSIM, TECH, PRM   tool overrides for running outside the course machines
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
STEP="${1:-}"
ZIP="$(realpath "${2:-$HERE/eec116_final.zip}")"
MAGIC="${MAGIC:-magic116}"; EXT2SIM="${EXT2SIM:-ext2sim116}"; IRSIM="${IRSIM:-irsim116}"
TECH="${TECH:-}"; PRM="${PRM:-}"
if [ -z "${COURSE:-}" ]; then
  if [ -f "$HERE/tbtest.cmd" ]; then COURSE="$HERE"; else COURSE="$HERE/../spec"; fi
fi
for f in "$ZIP" "$COURSE/tbtest.cmd" "$COURSE/1clk.cmd"; do
  [ -f "$f" ] || { echo "missing: $f"; exit 2; }
done

RUN="$HERE/checkoff_runs/$(date +%Y%m%d_%H%M%S)${STEP:+_step$STEP}"
mkdir -p "$RUN" && cd "$RUN" || exit 2
echo "run folder: $RUN"

# --- the TA's steps ---
unzip -q "$ZIP"
rm -f *.ext *.sim tbtest.cmd 1clk.cmd
cp "$COURSE/tbtest.cmd" "$COURSE/1clk.cmd" ./
if [ -n "$STEP" ]; then sed -i "s/^stepsize .*/stepsize $STEP/" mysetup.cmd; fi
if [ "${NOGUI:-0}" = 1 ]; then sed -i '/^analyzer/d' mysetup.cmd; fi
echo "mysetup.cmd: $(grep '^stepsize' mysetup.cmd)"

# extract top (magic), then build top.sim (ext2sim116 if it exists, otherwise inside magic)
{
  [ -n "$TECH" ] && echo "tech load \"$TECH\""
  echo "load top"
  echo "extract all"
  command -v "$EXT2SIM" >/dev/null || { echo "ext2sim labels on"; echo "ext2sim"; }
  echo "quit -noprompt"
} > extract.tcl
$MAGIC -dnull -noconsole extract.tcl > extract.log 2>&1
command -v "$EXT2SIM" >/dev/null && $EXT2SIM top >> extract.log 2>&1
[ -f top.sim ] || { echo "FAIL: top.sim was not made (see $RUN/extract.log)"; exit 1; }

# irsim: the course tbtest.cmd, then exit
printf '@ tbtest.cmd\nexit\n' > run.cmd
if [ -n "$PRM" ]; then $IRSIM "$PRM" top.sim -@ run.cmd < /dev/null > irsim.log 2>&1
else $IRSIM top.sim @ run.cmd < /dev/null > irsim.log 2>&1; fi

# --- result ---
W=$(grep -ci 'warning' extract.log); T=$(grep -c '^[np] ' top.sim)
S=$(grep -c 'time = ' irsim.log); P=$(grep -c 'pending events' irsim.log); F=$(grep -ci 'assertion failed' irsim.log)
echo "extraction warnings: $W   transistors: $T"
echo "irsim steps: $S   pending-event steps: $P   failed asserts: $F"
if [ "$P" -eq 0 ] && [ "$F" -eq 0 ] && [ "$S" -gt 0 ]; then echo "PASS"; exit 0; fi
echo "FAIL (details in $RUN/irsim.log)"; exit 1
