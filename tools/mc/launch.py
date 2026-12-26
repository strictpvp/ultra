import json,pathlib,os
mc=pathlib.Path.home()/'.minecraft';v=mc/'versions/26.3';pl=pathlib.Path.home()/'.local/share/PrismLauncher'
libs=[mc/'libraries'/l['downloads']['artifact']['path'] for l in json.loads((v/'26.3.json').read_text())['libraries'] if 'artifact' in l['downloads']];libs=[l for l in libs if l.exists()]
fab=os.path.exists('fabric')
if fab:
    for f in ('net.fabricmc.fabric-loader/0.20.1.json','net.fabricmc.intermediary/26.3.json'):
        for q in json.loads((pl/'meta'/f).read_text())['libraries']:
            g,a,ver=q['name'].split(':')[:3];p=pl/'libraries'/g.replace('.','/')/a/ver/f'{a}-{ver}.jar'
            if p.exists():libs=[x for x in libs if f'/{a}/' not in str(x)]+[p]
            else:print('missing',p)
W,H=open('size').read().split();cp=':'.join(map(str,[v/'26.3.jar']+libs))
os.execl(str(pl/'java/java-runtime-epsilon/bin/java'),'java','-Xmx'+os.environ.get('HEAP','2600')+'M','-XX:MaxDirectMemorySize=512M','-cp',cp,'net.fabricmc.loader.impl.launch.knot.KnotClient' if fab else 'net.minecraft.client.main.Main','--username','TestDriver','--version','26.3','--accessToken','0','--gameDir',os.getcwd(),'--assetsDir',str(pl/'assets'),'--assetIndex','34','--quickPlaySingleplayer','U','--width',W,'--height',H)
