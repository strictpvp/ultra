"""Which game the world is made for, and its own files (read only: shaders, skins, pictures of the HUD). 26.4 and 26.4.1 take the same packs; the world is marked as one of 26.4, so both open it."""
from pathlib import Path
import json,zipfile
H=Path.home();PRISM=H/'.local/share/PrismLauncher';VERSION='26.4'
def find(v):
    q=[H/f'.minecraft/versions/{v}/{v}.jar',PRISM/f'libraries/com/mojang/minecraft/{v}/minecraft-{v}-client.jar']
    return next((p for p in q if p.exists()),None)
JAR=find(VERSION) or find('26.4.1')
if not JAR:raise SystemExit(f'the client jar of {VERSION} is missing')
ABOUT=json.loads(zipfile.ZipFile(JAR).read('version.json'));P=ABOUT['pack_version'];DATA=[P['data_major'],P['data_minor']];RES=[P['resource_major'],P['resource_minor']];WORLD=5136
