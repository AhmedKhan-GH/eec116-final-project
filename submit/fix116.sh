#!/bin/bash
# fix116.sh: find magic116 / ext2sim116 / irsim116 on this machine and make them work in tcsh.
#   bash fix116.sh        then open a new terminal (or: source ~/.cshrc)
# Writes ~/.cshrc116 and adds one line to ~/.cshrc that sources it. Prints a report either way.

SETUP=${SETUP:-/software/magic/116}
TOOLS="magic116 ext2sim116 irsim116"
OUT=$HOME/.cshrc116
REPORT=$HOME/fix116_report.txt
exec > >(tee "$REPORT") 2>&1

echo "== host: $(hostname)   shell: $SHELL"
echo "== $SETUP:"; ls -l "$SETUP" 2>&1

# 1. the course setup files (needed to see what they do)
for f in "$SETUP"/DOT2.cshrc "$SETUP"/DOT.cshrc "$SETUP"/DOT.magic; do
  [ -f "$f" ] && { echo "== $f:"; cat "$f"; }
done

# 2. look for the three commands as real files
declare -A FOUND
DIRS="$SETUP /usr/local/bin /software/magic /software/bin /opt /usr/bin"
for t in $TOOLS; do
  p=$(command -v "$t" 2>/dev/null)
  [ -z "$p" ] && p=$(find $DIRS -maxdepth 4 -name "$t" \( -type f -o -type l \) 2>/dev/null | head -1)
  FOUND[$t]=$p
  echo "== $t: ${p:-not found as a file}"
done

# 3. aliases the course file defines (possibly inside an if that skipped on this host)
ALIASES=$(grep -hE "^[[:space:]]*alias[[:space:]]+(magic116|ext2sim116|irsim116)\b" "$SETUP"/*cshrc* 2>/dev/null | sed 's/^[[:space:]]*//')
[ -n "$ALIASES" ] && { echo "== aliases in the course setup:"; echo "$ALIASES"; }

# 4. write ~/.cshrc116
{
  echo "# written by fix116.sh"
  echo "if ( -r $SETUP/DOT2.cshrc ) source $SETUP/DOT2.cshrc"
  for t in $TOOLS; do
    [ -n "${FOUND[$t]}" ] && echo "alias $t '${FOUND[$t]}'"
  done
  echo "$ALIASES" | while read -r a; do
    [ -z "$a" ] && continue
    t=$(echo "$a" | awk '{print $2}')
    [ -n "${FOUND[$t]}" ] && continue
    echo "$a"
  done
} > "$OUT"
[ -e "$HOME/.magicrc" ] || { [ -f "$SETUP/DOT.magic" ] && ln -s "$SETUP/DOT.magic" "$HOME/.magicrc"; }
grep -q "cshrc116" "$HOME/.cshrc" 2>/dev/null || echo "source ~/.cshrc116" >> "$HOME/.cshrc"

echo "== wrote $OUT:"; cat "$OUT"

# 5. check in a fresh tcsh
echo "== check:"
OK=1
for t in $TOOLS; do
  r=$(tcsh -c "source ~/.cshrc >& /dev/null; which $t" 2>&1 | tail -1)
  echo "  $t -> $r"
  case "$r" in *"not found"*|"") OK=0;; esac
done
if [ $OK = 1 ]; then
  echo "OK: open a new terminal (or: source ~/.cshrc), then run magic116 top.mag"
else
  echo "NOT FIXED: this machine may not have the course tools. Send $REPORT to get help,"
  echo "or log into a Kemper 2107 / ECE Linux workstation and run this again."
fi
