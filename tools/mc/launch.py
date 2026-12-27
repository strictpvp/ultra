import json,pathlib,os
pl=pathlib.Path.home()/'.local/share/PrismLauncher';V=os.environ.get('MC','26.4.1');meta=json.loads((pl/f'meta/net.minecraft/{V}.json').read_text());libs=[]      # MC=26.4 starts the older one
def lib(name):
    g,a,ver,*c=name.split(':');return pl/'libraries'/g.replace('.','/')/a/ver/f"{a}-{ver}{'-'+c[0] if c else ''}.jar"
for l in meta['libraries']:
    if lib(l['name']).exists():libs.append(lib(l['name']))
for f in (pl/'meta/org.lwjgl3').glob('3.4.3-mojang.json'):libs+=[lib(l['name']) for l in json.loads(f.read_text())['libraries'] if lib(l['name']).exists()]
fab=os.path.exists('fabric')
if fab:
    for f in ('net.fabricmc.fabric-loader/0.20.1.json',f'net.fabricmc.intermediary/{V}.json'):
        for q in json.loads((pl/'meta'/f).read_text())['libraries']:
            p=lib(q['name']);a=q['name'].split(':')[1]
            if p.exists():libs=[x for x in libs if f'/{a}/' not in str(x)]+[p]
            else:print('missing',p)
W,H=open('size').read().split();cp=':'.join(map(str,[pl/f'libraries/com/mojang/minecraft/{V}/minecraft-{V}-client.jar']+libs))
os.execl(str(pl/'java/java-runtime-epsilon/bin/java'),'java','-Xmx'+os.environ.get('HEAP','2600')+'M','-XX:MaxDirectMemorySize=512M','-cp',cp,'net.fabricmc.loader.impl.launch.knot.KnotClient' if fab else 'net.minecraft.client.main.Main','--username','TestDriver','--version',V,'--accessToken','0','--gameDir',os.getcwd(),'--assetsDir',str(pl/'assets'),'--assetIndex',meta['assetIndex']['id'],'--quickPlaySingleplayer','U','--width',W,'--height',H)
