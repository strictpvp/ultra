TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
T=$TOOLS/mc
for p in $(pgrep -f "gamescope --backend headless|bash inner.sh|--username TestDriver"); do tr '\0' ' ' < /proc/$p/cmdline | grep -qE "TestDriver|inner.sh" && kill $p 2>/dev/null; done; rm -f $T/display
# java does not always end when its screen goes first: wait for the one of this folder, then make it
own(){ for p in $(pgrep -f -- "--username TestDriver"); do [ "$(readlink /proc/$p/cwd)" = "$T" ] && echo $p; done; }
for i in 1 2 3 4 5 6; do [ "$(own)" ] || break; sleep .5; done; for p in $(own); do kill -9 $p 2>/dev/null; done
