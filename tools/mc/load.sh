# load.sh [players] [count] [pack folder]: what the server has to do for so many players far from each other, driven by one (crowd.py)
cd "$(dirname "$0")"; T=$PWD; N=${1:-3}; bash stop.sh; sleep 1; rm -rf saves/U; mkdir -p saves; cp -r ${3:-../../dist/ULTRA} saves/U; python3 -c "
import gzip,pathlib
p=pathlib.Path('saves/U/level.dat');p.write_bytes(gzip.compress(gzip.decompress(p.read_bytes()).replace(b'allowCommands\0',b'allowCommands\1')))"
python3 crowd.py $N $2; KEEP=1 bash go.sh 3 | head -1; . ./env.sh
say(){ until grep -q "Running function $1" client.log; do cmd "/function $1"; sleep 1; done; }
sp(){ local n; n=$(grep -c "Server: Sprint completed" client.log); cmd "/tick sprint $1"; for i in $(seq 120); do [ $(grep -c "Server: Sprint completed" client.log) -gt $n ] && break; sleep .5; done; grep "Server: Sprint completed" client.log | tail -1 | grep -o "[0-9.]* ms per tick"; }
if [ $N -gt 1 ]; then say bench:go; for i in $(seq 60); do cmd "/scoreboard players get #ready p$((N-1))"; sleep 1; grep -q "ready has 1 .p$((N-1))" client.log && break; done; sleep 3; say bench:apart; say bench:fresh; fi
sleep ${WAIT:-45}; if [ "$2" ]; then say bench:zero; sleep 25; xdotool key Escape; sleep 5; python3 top.py; else for i in 1 2 3; do sp 200; done; get live; for t in car npc prop; do cmd "/execute if entity @e[type=item_display,tag=u.$t]"; done; sleep .5; grep "CHAT.*Test passed" client.log | tail -3 | grep -o "Count.*" | tr '\n' ' '; echo "(cars, people, things)"; fi
[ "$STAY" ] || bash stop.sh
