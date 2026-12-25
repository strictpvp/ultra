TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
T=$TOOLS/mc; cd $T; rm -f display; [ "$KEEP" ] || { rm -rf saves/U; mkdir -p saves; cp -r $TOOLS/../dist/ULTRA saves/U
python3 - <<'P'
import gzip,os,pathlib
p=pathlib.Path('saves/U/level.dat');d=gzip.decompress(p.read_bytes()).replace(b'allowCommands\0',b'allowCommands\1');i=d.index(b'\4\0\4Time')+7
if os.environ.get('AGE'):d=d[:i]+int(os.environ['AGE']).to_bytes(8,'big')+d[i+8:]      # age of the world: 0 is 7:30, 1000 an hour
p.write_bytes(gzip.compress(d))
P
}
[ -f dbg.py ] && python3 dbg.py; read W H < size
ALSOFT_DRIVERS=null exec timeout 1500 gamescope --backend headless -W $W -H $H -r 240 -- bash inner.sh > client.log 2>&1
