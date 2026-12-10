#!/usr/bin/env bash
# Changes the stepsize in the submission and rebuilds eec116_final.zip, then runs the checkoff on it.
#
#   ./set_stepsize.sh 3.20
#
# The old zip is kept as eec116_final_<old stepsize>.zip.  Extra environment settings pass through to run_checkoff.sh.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
NEW="${1:?usage: ./set_stepsize.sh <stepsize in ns>}"
STAGE="$HERE/stage_v4"
OLD=$(awk '/^stepsize/{print $2}' "$STAGE/mysetup.cmd")
sed -i "s/^stepsize .*/stepsize $NEW/" "$STAGE/mysetup.cmd"
[ -f "$HERE/eec116_final.zip" ] && mv "$HERE/eec116_final.zip" "$HERE/eec116_final_$OLD.zip"
(cd "$STAGE" && zip -q "$HERE/eec116_final.zip" *.mag mysetup.cmd)
echo "stepsize $OLD -> $NEW; zip rebuilt ($(unzip -l "$HERE/eec116_final.zip" | tail -1 | awk '{print $2}') files)"
"$HERE/run_checkoff.sh"
