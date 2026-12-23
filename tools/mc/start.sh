TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
T=$TOOLS/mc; cd $T; rm -f display; [ "$KEEP" ] || { rm -rf saves/U; cp -r $TOOLS/../dist/ULTRA saves/U
python3 - <<'P'
import gzip,pathlib
p=pathlib.Path('saves/U/level.dat');p.write_bytes(gzip.compress(gzip.decompress(p.read_bytes()).replace(b'allowCommands\0',b'allowCommands\1')))
P
}
[ -f dbg.py ] && python3 dbg.py; read W H < size
ALSOFT_DRIVERS=null exec timeout 1500 gamescope --backend headless -W $W -H $H -r 240 -- bash inner.sh > client.log 2>&1
