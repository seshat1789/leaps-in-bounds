"""Join exact field certificates to Matsumoto catalogue rows and check their restrictions."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import lzma
from pathlib import Path
from itertools import combinations
import subprocess
import sys
from geometry import Geometry, triples
from field_audit import load_catalogue

HERE=Path(__file__).resolve().parent
SHA={
    'r03n07.txt':'bc5d81f4793e2ec24cf28e99c0057f79f5ac8e986ac56d0272f61e3847e33bc2',
    'r03n08.txt':'588cb9b92a43a9addaed1aee43e07928d18e4f4ef10084e441e630a67f370f94',
    'r03n09.txt':'bf3bf5e162d3687cbe3e8aa40d174d45f67dc9231ce3454de5b89ff9d492ca14',
    'r03n10.txt.xz':'5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49',
    'unorientable10.txt':'2bb7349d3459e80e3fa79e10c2452e950576c1d6e005793d5b686134fea28be4',
    'corey-3lines.dat':'9f2661366f17c9810b3aef473e23670757fc0d63f748bf7fa0ccd05d8f5dbf25',
    'corey-nonrealizable.dat':'8e07db187efce5df95f711f862ed14d6afbc5462ea054cc9511c094131280820',
}
def read(path):
    return json.loads(path.read_bytes())

def decode_shape(key):
    mask=int(key,16)
    bits=[t for i,t in enumerate(combinations(range(10),3)) if mask>>i&1]
    lines=set()
    for pair in combinations(range(10),2):
        on_line=set().union(*(set(t) for t in bits if pair[0] in t and pair[1] in t))
        if on_line:
            lines.add(tuple(sorted(on_line)))
    return Geometry(10,lines)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('data','rational','exceptions','complex','irrational','finite','out'):
        parser.add_argument('--'+arg,type=Path,required=True)
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    for name,pin in SHA.items():
        assert hashlib.sha256((a.data/name).read_bytes()).hexdigest()==pin,name
    for folder,script,args in [(a.rational,'verify.py',[a.data/'r03n10.txt.xz']),
                               (a.exceptions,'replay.py',[]),(a.complex,'replay.py',[]),
                               (a.finite,'replay.py',[a.data/'r03n10.txt.xz'])]:
        subprocess.run([sys.executable,str(folder/script),*map(str,args)],check=True)
    graphs,indices={},{}
    for n in (7,8,9,10):
        graphs[n],indices[n]=load_catalogue(a.data/(f'r03n{n:02d}.txt'+('.xz' if n==10 else '')),n)
    ordered=lzma.decompress((a.data/'r03n10.txt.xz').read_bytes()).decode('ascii').splitlines()
    original={s:i for i,s in enumerate(ordered)}
    status={}
    def assign(i,label):
        assert i in graphs[10] and i not in status,(i,label,status.get(i))
        status[i]=label
    with lzma.open(a.rational/'matrices.txt.xz','rt') as matrices:
        for line in matrices:
            assign(int(line.split(None,1)[0]),'rational')
    for r in read(a.irrational)['shapes']:
        label=indices[10].find(Geometry(10,r['rich_lines']))
        degrees=set(map(int,r['degrees']))
        assert len(degrees)==1
        assign(label,{2:'real-quadratic',3:'real-cubic'}[degrees.pop()])
    for r in read(a.exceptions/'certificates.json'):
        i=indices[10].find(decode_shape(r['shape']))
        if 'points' in r:
            assert status[i]=='rational'
        else:
            assign(i,'orientable-noncomplex')
    unorientable={original[w] for w in (a.data/'unorientable10.txt').read_text().splitlines()}
    covered=set()
    for name,label in [('complex.json','complex-nonreal'),('noncomplex.json','unorientable-noncomplex')]:
        for r in read(a.complex/name):
            i=indices[10].find(decode_shape(r['shape']))
            assign(i,label)
            covered.add(i)
    assert covered==unorientable and set(status)==set(graphs[10])
    fields={'Q':{i for i,f in status.items() if f=='rational'},
            'R':{i for i,f in status.items() if f in {'rational','real-quadratic','real-cubic'}},
            'C':{i for i,f in status.items() if 'noncomplex' not in f}}
    finite_records=json.loads(lzma.decompress((a.finite/'proofs.json.xz').read_bytes()))
    assert {r['index'] for r in finite_records}==set(status)-fields['C']
    exceptional={r['index']:r['allowed'][0] if r['allowed'] and 'rejection' not in r else None for r in finite_records}
    fields['some field']=fields['C']|{i for i,p in exceptional.items() if p is not None}
    reduced={i for i,g in graphs[10].items() if all(sum(j in line for line in g.lines)>=3 for j in range(10))}
    assert reduced=={original[w] for w in (a.data/'corey-3lines.dat').read_text().splitlines()}
    assert reduced-fields['C']=={original[w] for w in (a.data/'corey-nonrealizable.dat').read_text().splitlines()}
    minors={}
    for n in (10,9,8,7):
        ds=({i:{indices[n-1].find(d) for j in range(n) if len((d:=g.delete(j)).zeros)<len(triples(n-1))}
             for i,g in graphs[n].items()} if n>7 else {i:set() for i in graphs[7]})
        lower={f:set().union(*(ds[i] for i in ids)) for f,ids in fields.items()}
        mins={}
        for f,ids in fields.items():
            no=set(graphs[n])-ids
            mins[f]={'realizable':len(ids),'excluded':len(no),'minimal_ids':sorted(i for i in no if ds[i]<=lower[f])}
        minors[n]=mins
        fields=lower
    with (a.out/'catalogue.tsv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream,delimiter='\t',lineterminator='\n')
        writer.writerow(['catalogue_index','characteristic_zero_status','char_if_no_complex_model'])
        for i in sorted(status):
            char='' if i not in exceptional else 'none' if exceptional[i] is None else str(exceptional[i])
            writer.writerow([i,status[i],char])
    report={'simple':len(status),'field_status':dict(sorted(Counter(status.values()).items())),
            'no_complex_by_characteristic':dict(sorted(Counter(str(v) for v in exceptional.values()).items())),
            'three_lines':len(reduced),'three_lines_complex':len(reduced & {i for i,s in status.items() if 'noncomplex' not in s}),'minor_census':minors}
    (a.out/'reference.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['field_status'])
    for n,fs in minors.items():
        print(n,{f:(v['realizable'],len(v['minimal_ids'])) for f,v in fs.items()})

if __name__=='__main__':
    main()
