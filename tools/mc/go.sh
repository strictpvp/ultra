TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
T=$TOOLS/mc; bash $T/stop.sh; sleep 1; cd $T; : > client.log; (setsid bash start.sh >/dev/null 2>&1 &); for i in $(seq 100); do sleep 1; grep -q "joined the game" client.log && break; done; echo "joined after $i s"; sleep 1; . ./env.sh; sleep ${1:-6}
grep -vE "^\s+at |Setting user|narr|LWJGL|advancements|Found new data|xkb|XKEY|Realms|JWT" client.log | grep -iE "error|exception|fail|couldn|GLSL|shader" | sort | uniq -c | head -${2:-12} | cut -c1-300
