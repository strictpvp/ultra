"""The functions of place 0 under their plain names, as the tests know them (see places.py)."""
import re
def plain(c):return re.sub(r'(#\w+) p0\b',r'\1 v',c.replace('ultra:s0/','ultra:'))
def one(F):return {n.removeprefix('s0/'):[plain(c) for c in l] for n,l in F.items() if not re.match(r's[123]/',n)}
