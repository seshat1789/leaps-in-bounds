"""Independently verify stratum charges by enumerating disjoint fixed-line matchings."""
from argparse import ArgumentParser
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import math
import json

from lift import geometry, initial

def independent(n,multiple):
    labels=frozenset(range(n))
    mask=lambda points:sum(1<<p for p in points)
    multiple={frozenset(i for i in labels if m>>i&1) for m in multiple}
    lines=multiple | {frozenset(pair) for pair in combinations(labels,2)
                      if not any(set(pair)<=m for m in multiple)}
    pinned={i for i in labels if sum(i in m for m in multiple)>=2}
    fixed=sorted((m for m in lines if m in multiple or m<=pinned),key=mask)
    caps={}
    def enumerate_matchings(remaining,used,chosen):
        if len(chosen)>=2:
            for a,b in combinations(chosen,2):
                k=tuple(sorted((mask(a),mask(b))))
                caps[k]=max(caps.get(k,0),len(chosen))
        for j,line in enumerate(remaining):
            if line.isdisjoint(used):
                enumerate_matchings(remaining[j+1:],used|line,chosen+[line])
    enumerate_matchings(fixed,frozenset(),[])
    edge_count={a:Fraction(len(a)) for a in lines}
    vertex_count=Fraction(0)
    face_count=Fraction(1+sum(sum(i in a for a in lines)-1 for i in labels))
    edge_total=Fraction(sum(map(len,lines)))
    outputs={}
    for a,b in combinations(lines,2):
        if not a.isdisjoint(b):continue
        key=tuple(sorted((mask(a),mask(b))))
        k=caps.get(key,2)
        vertex_count+=Fraction(2,k*(k-1))
        face_count+=Fraction(2,k)
        edge_total+=Fraction(2,k-1)
        edge_count[a]+=Fraction(1,k-1);edge_count[b]+=Fraction(1,k-1)
        if k==2:outputs[key]=1
    outputs.update({(mask(a),):math.ceil(value) for a,value in edge_count.items()})
    outputs[(0,)]=math.ceil(face_count)
    return (math.ceil(face_count),math.ceil(edge_total),math.ceil(vertex_count)),outputs

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('table',type=Path)
    parser.add_argument('--stride',type=int,default=1)
    args=parser.parse_args();rows=checks=0
    for old,_ in initial(args.table)[::args.stride]:
        expected,places=independent(10,old)
        if geometry(10,old)[:3]!=expected or dict(geometry(10,old,True))!=places:
            raise ValueError(f'Independent matching and placement counts disagree for {old}')
        checks+=len(places);rows+=1
    print(json.dumps({'tenPointShapesChecked':rows,'placementRolesChecked':checks}))
if __name__=='__main__':main()
