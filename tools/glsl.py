"""Expands the includes of the item shaders and lets glslang look at them (the built resource pack must exist)."""
import re,subprocess,zipfile,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];jar=zipfile.ZipFile(Path.home()/'.minecraft/versions/26.3/26.3.jar');T=Path(sys.argv[1]);seen=set()
def inc(m):
    ns,n=m[1].split(':')
    if m[1] in seen:return ''
    seen.add(m[1]);p=T/f'assets/{ns}/shaders/include/{n}'
    return expand(p.read_text() if p.exists() else jar.read(f'assets/{ns}/shaders/include/{n}').decode())
def expand(s):return re.sub(r'#include <([^>]+)>',inc,re.sub(r'(?m)^#version.*$','',s))
for f in sorted(T.glob('assets/*/shaders/**/*.?sh')):
    seen.clear();s='#version 330 core\n#extension GL_ARB_separate_shader_objects : enable\n#extension GL_ARB_shading_language_420pack : enable\n'+expand(f.read_text()).replace('gl_VertexIndex','gl_VertexID');o=Path(sys.argv[2])/('x.vert' if f.suffix=='.vsh' else 'x.frag');o.write_text(s)
    r=subprocess.run(['glslangValidator',str(o)],capture_output=True,text=True);l=[x for x in r.stdout.split('\n') if 'ERROR' in x][:6];print(f.name,'ok' if not l else l)
    for x in l[:3]:
        k=re.search(r':(\d+):',x)
        if k:print('   ',s.split('\n')[int(k[1])-1][:200])
