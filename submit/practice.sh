#!/bin/bash
# practice.sh: the checkoff, start to finish, in a fresh practice folder.
#   bash practice.sh            # folder ~/Desktop/practice
#   bash practice.sh ~/other    # another folder (it is deleted and recreated)
# Steps: git pull, fresh folder, unzip the submission, the TA's rm and cp, then
#   magic116 top.mag   -> you type:  extract all   then   quit -noprompt
#   ext2sim116 top     (automatic)
#   irsim116 top.sim   -> you type:  @ tbtest.cmd
REPO=$(cd "$(dirname "$0")/.." && pwd)
P=${1:-$HOME/Desktop/practice}

# run a 116 command whether it is a program on PATH or a function/alias from ~/.bashrc
run(){ if type -P "$1" >/dev/null; then "$@"; else bash -ic "$*"; fi; }

echo "== updating $REPO"
git -C "$REPO" pull -q || echo "   (git pull failed; using the files already here)"
echo "   $(git -C "$REPO" log --oneline -1)"

echo "== fresh folder $P"
rm -rf "$P" && mkdir -p "$P" && cd "$P" || exit 1
cp "$REPO/submit/eec116_final.zip" download.zip
unzip -q download.zip
rm -f *.ext *.sim tbtest.cmd 1clk.cmd
cp "$REPO/spec/tbtest.cmd" "$REPO/spec/1clk.cmd" ./
echo "   $(ls *.mag | wc -l) .mag files, $(grep '^stepsize' mysetup.cmd)"
echo "   analyzer lines:"; grep '^analyzer' mysetup.cmd | sed 's/^/     /'

echo
echo "== magic116 top.mag"
echo "   In the magic console type:   extract all     (wait for the prompt)"
echo "   then:                        quit -noprompt"
run magic116 top.mag
[ -f top.ext ] || { echo "top.ext was not made: run 'extract all' in magic before quitting."; exit 1; }

echo "== ext2sim116 top"
run ext2sim116 top
[ -f top.sim ] || { echo "top.sim was not made."; exit 1; }

echo "== irsim116 top.sim"
echo "   In tkcon type once:   @ tbtest.cmd"
echo "   Pass = Edit > Find finds no 'Assert' and no 'pending'."
run irsim116 top.sim
