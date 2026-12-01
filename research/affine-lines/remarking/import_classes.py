"""Expand the long-flat catalogue's lossless keys for the marking-orbit check."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

EXPECTED='97fc531774a4c963daa99420c258d48c9ddd3da69b3e620f79bdf591947b3a8f'
def word(key):
    if key=='near-pencil':
        return ''.join('0' if c<9 else '+' for c in range(10) for b in range(c) for a in range(b))
    blocks=base64.b64decode(key,validate=True)
    assert len(blocks)==24 and max(blocks)<243
    return ''.join('-0+'[(v//power)%3] for v in blocks for power in (81,27,9,3,1))

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('classes',type=Path);p.add_argument('cache',type=Path)
a=p.parse_args()
assert hashlib.sha256(a.classes.read_bytes()).hexdigest()==EXPECTED
a.cache.mkdir(exist_ok=True,parents=True)
with a.classes.open() as src,(a.cache/'classes.jsonl').open('w',encoding='ascii') as allrows,(a.cache/'forbidden.jsonl').open('w',encoding='ascii') as bad:
    for row in src:
        key,largest,markings,field=row.split()
        item=dict(key=key,max=int(largest),markings=int(markings),word=word(key))
        print(json.dumps(item,separators=(',',':')),file=allrows)
        if field=='nonreal':print(json.dumps({'key':key}),file=bad)
