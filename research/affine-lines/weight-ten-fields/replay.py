"""Check the exact field partition at incidence weight ten using the signed abstract census."""
import argparse
import gzip
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).parent.resolve()
TRIPLES=sorted(itertools.combinations(range(10),3),key=lambda tr:tr[::-1])
def read_lines(path):
    return [json.loads(row) for row in path.read_text().splitlines() if row]
def signed_word(columns):
    signs=[]
    for a,b,c in TRIPLES:
        x,y,z=columns[a];h,i,j=columns[b];l,m,n=columns[c]
        d=x*i*n+y*j*l+z*h*m-z*i*l-y*h*n-x*j*m
        signs.append('+' if d>0 else '-' if d<0 else '0')
    return ''.join(signs)
def weight(word):
    lines={}
    for triple,s in zip(TRIPLES,word):
        if s=='0':
            for pair in itertools.combinations(triple,2):
                lines.setdefault(pair,set()).update(triple)
    return sum(len(f)-2 for f in {frozenset(points) for points in lines.values()})
def check(abstract,perles,output):
    rows=read_lines(abstract/'classes.jsonl')
    classes={r['key']:r for r in rows}
    assert len(rows)==len(classes)==45106
    fields={}
    def add(key,field):
        if key in fields or key not in classes:raise ValueError('Overlapping or unknown signed class '+key)
        fields[key]=field
    with gzip.open(HERE/'integer-matrices.txt.gz','rt',encoding='ascii') as witnesses:
        for index,line in enumerate(witnesses,1):
            key,*coords=line.split();p=list(map(int,coords))
            if len(p)!=30:raise ValueError('Expected thirty homogeneous integer entries')
            points=[p[i:i+3] for i in range(0,30,3)]
            if signed_word(points)!=classes[key]['word']:
                raise ValueError(f'Witness line {index} disagrees with catalogue class {key}')
            add(key,'rational')
    prior=json.loads(perles.read_text())
    for key in prior['real_keys']:
        if key in classes:add(key,'irrationalPerles')
    exclusions=json.loads((abstract/'joins.json').read_text())['categories']['historic']
    for r in exclusions:
        if classes[r['key']]['marks']!=r['marks']:raise ValueError('Historical marking mismatch')
        add(r['key'],'nonreal')
    if set(fields)!=set(classes):raise ValueError('Incomplete field classification')
    if any(len(r['word'])!=120 or weight(r['word'])!=10 for r in rows):raise ValueError('Wrong weight')
    summary={}
    for field in sorted(set(fields.values())):
        records=sorted((r for r in rows if fields[r['key']]==field),key=lambda r:r['key'])
        payload=''.join(' '.join(str(r[x]) for x in ('key','g','marks','F','orbits'))+'\n' for r in records)
        summary[field]=dict(classes=len(records),markings=sum(r['marks'] for r in records),
                            chamberOrbits=sum(r['orbits'] for r in records),sha256=hashlib.sha256(payload.encode('ascii')).hexdigest())
    if summary!=json.loads((HERE/'reference.json').read_text()):raise ValueError('Field or orbit summary mismatch')
    if output:output.write_bytes(''.join(json.dumps(dict(**r,field=fields[r['key']]),separators=(',',':'))+'\n' for r in rows).encode())
    return summary
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--abstract',type=Path,required=True,help='Weight-ten replay directory with classes.jsonl and joins.json')
    parser.add_argument('--perles',type=Path,required=True,help='Perles extension geometry reference.json')
    parser.add_argument('--output',type=Path,help='Optional classified JSONL output')
    a=parser.parse_args();print(json.dumps(check(a.abstract,a.perles,a.output),indent=2))
if __name__=='__main__':main()
