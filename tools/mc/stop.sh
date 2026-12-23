TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
T=$TOOLS/mc
for p in $(pgrep -f "gamescope --backend headless|bash inner.sh|--username TestDriver"); do tr '\0' ' ' < /proc/$p/cmdline | grep -qE "TestDriver|inner.sh" && kill $p 2>/dev/null; done; rm -f $T/display
