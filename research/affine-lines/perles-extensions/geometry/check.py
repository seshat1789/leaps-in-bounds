"""Audit exact coordinates and join the signed outputs to the independent abstract census."""
from pathlib import Path
from hashlib import sha256
from itertools import permutations
import argparse
import json
from enumerate import ROOT, labeled_model, pairs, triples, norm
from perles_field import SIGNS

def determinant(u,v,w):
    # Direct six-product Leibniz expansion in Z[sqrt(5)].
    a=b=0
    for i,j,k in permutations(range(3)):
        x,y=u[i]; z,t=v[j]; h,l=w[k]
        m,n=x*z+5*y*t, x*t+y*z
        sign=-1 if ((i>j)+(i>k)+(j>k))%2 else 1
        a+=sign*(m*h+5*n*l);b+=sign*(m*l+n*h)
    if a*b>=0:return '+' if a+b>0 else '-' if a+b<0 else '0'
    return '+' if (a>0)==(a*a>5*b*b) else '-'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('abstract',type=Path)
    args=parser.parse_args()
    def read(name):
        return (args.abstract/name).read_text().splitlines()
    words={norm(w):key for w,key in map(str.split,read('extensions.tsv'))}
    types={r['key']:r for r in map(json.loads,read('types.jsonl'))}
    alignments={(s,tuple(o),m):p for s in (1,-1) for p,o,m in labeled_model(s)}
    for pts in alignments.values():
        assert ''.join(determinant(pts[i],pts[j],pts[k]) for i,j,k in triples)==SIGNS.decode()
    real=set()
    seen=set()
    for r in map(json.loads,(ROOT/'witnesses.jsonl').read_text().splitlines()):
        pts=alignments[r['branch'],tuple(r['order']),r['mask']]
        w=''.join(determinant(pts[i],pts[j],r['point']) for i,j in pairs)
        assert w==r['suffix'] and w not in seen;seen.add(w);real.add(words[w])
    bad=set(types)-real
    assert {words[w] for w in set(words)-seen}==bad
    assert bad==set(json.loads((args.abstract/'overlap.json').read_text())['old'])
    def summary(keys):
        return dict(projective=len(keys),markings=sum(types[k]['marks'] for k in keys),
                    chamber_orbits=sum(types[k]['orbits'] for k in keys))
    result=dict(real_irrational=summary(real),nonreal=summary(bad),
                labeled_suffixes=dict(real=len(seen),abstract=len(words)),
                real_keys=sorted(real),nonreal_keys=sorted(bad),
                witnesses_sha256=sha256((ROOT/'witnesses.jsonl').read_bytes()).hexdigest())
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
