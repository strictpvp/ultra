TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# go2.sh: full build, stop on failure, then the hidden game
S=$TOOLS; cd $TOOLS/..; python3 $S/quick.py full > $S/build.log 2>&1 || { tail -12 $S/build.log; exit 1; }; tail -2 $S/build.log
bash $S/mc/go.sh ${1:-4} 30 2>&1 | grep -v "_interface_variable\|ClassNotFound\|workarounds\|device ext\|Xkb\|XKEY\|opcode\|erial number\|user properties\|^$\|status=401\|Status: 401"
