"""Select nine-element deletions supporting two distinct four-point flats."""
from itertools import combinations
from pathlib import Path
import argparse

def select(words, path):
    triples=sorted(combinations(range(9),3),key=lambda t:t[::-1])
    groups={frozenset(triples.index(t) for t in combinations(flat,3)):flat
            for flat in combinations(range(9),4)}
    by_shape={0:0,1:0}
    out=[]
    for i,word in enumerate(words):
        if word.count('0')!=8:
            continue
        zeros=frozenset(j for j,s in enumerate(word) if s=='0')
        flats=[(indices,flat) for indices,flat in groups.items() if indices<=zeros]
        if len(flats)!=2 or flats[0][0]|flats[1][0]!=zeros:
            continue
        a,b=[f for _,f in flats]
        meet=len(set(a)&set(b))
        if meet>1:
            raise ValueError('Two distinct rank-two flats meet at multiple labels')
        out.append(f"{i} {''.join(map(str,a))} {''.join(map(str,b))} {word}")
        by_shape[meet]+=1
    path.write_bytes(('\n'.join(out)+('\n' if out else '')).encode())
    return by_shape

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('catalogue',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    for label in ('positive','negative'):
        print(label,select((a.catalogue/(label+'-parents.txt')).read_text().splitlines(),a.out/(label+'.txt')))
