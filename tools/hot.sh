TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# hot.sh ds: parts of the pack into the running hidden game
S=$TOOLS; cd $TOOLS/..; P=; for k in $@; do python3 $S/quick.py $k > $S/build_$k.log 2>&1 & P="$P $!"; done; for p in $P; do wait $p || { for f in $S/build_?.log; do tail -n 4 $f; done; exit 1; }; done; cd $S/mc; . ./env.sh
case "$*" in *d*) cmd "/reload";; esac; case "$*" in *s*) n=$(grep -c 'shulker_boxes.png-atlas' client.log); xdotool keydown F3; xdotool key t; xdotool keyup F3; for i in $(seq 60); do sleep .5; [ $(grep -c 'shulker_boxes.png-atlas' client.log) -gt $n ] && break; done;; esac; sleep ${W:-2.5}; cmd "/function minecraft:hello_none" ; tail -200 client.log | grep -iE "error|fail|invalid" | grep -v "hello_none\|user prop" | tail -5 | cut -c1-300
