TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
T=$TOOLS/mc
[ -s $T/display ] || { echo "no test display"; exit 1; }
export DISPLAY=$(cat $T/display); unset WAYLAND_DISPLAY
[ "$DISPLAY" != "$(cat $T/realdisplay 2>/dev/null)" ] || { echo "real display, abort"; exit 1; }
cmd(){ printf %s "$1" | timeout 20 xclip -selection clipboard -loops 0 >/dev/null 2>&1 & sleep .08; xdotool key t; sleep ${WAIT:-.22}; xdotool key ctrl+v; sleep ${WAIT:-.1}; xdotool key Return; sleep ${WAIT:-.15}; }      # WAIT=.5 on a slow computer: letters typed too early end up in the chat
shot(){ local n m; rm -f $T/screenshots/*.png; xdotool key F2; for i in $(seq 30); do sleep .1; ls $T/screenshots/*.png >/dev/null 2>&1 && break; done; n=-1; while m=$(stat -c %s $T/screenshots/*.png); [ "$m" != "$n" ] || [ "$m" = 0 ]; do n=$m; sleep .4; done; mv "$(ls -t $T/screenshots/*.png|head -1)" $T/$1.png; }
sheet(){ local out n; out=$1; tile=$2; shift 2; ffmpeg -v error -y $(for i in "$@"; do echo -i $T/$i.png; done) -filter_complex "$(n=0; for i in "$@"; do echo -n "[$n:v]scale=${SC:-640}:-1[s$n];"; n=$((n+1)); done; n=0; for i in "$@"; do echo -n "[s$n]"; n=$((n+1)); done)concat=n=$#:v=1,tile=$tile" -frames:v 1 $T/$out.jpg; }
fps(){ xdotool key F3; sleep 3.5; shot f_$1; xdotool key F3; ffmpeg -v error -y -i $T/f_$1.png -vf crop=700:50:0:0 $T/c_$1.png; }
pos(){ cmd "/function at {x:$1,z:$2,y:${5:-0},w:$3,p:$4}"; sleep ${W:-3}; }
home(){ local p; p=${PLACE:-0}; grep -rqs "#$1 p$p " $T/saves/U/datapacks/ultra/data/ultra/function/s$p && echo p$p || echo v; }      # where a number of the player under test stands, see places.py
get(){ for k in "$@"; do cmd "/scoreboard players get #$k $(home $k)"; done; sleep .3; grep "CHAT.*has " client.log | tail -$# | sed 's/.*CHAT\] //' | tr '\n' ' '; echo; }
