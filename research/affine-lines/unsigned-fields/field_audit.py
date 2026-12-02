"""Audit signed field classes, unsigned catalogue IDs and deletion-minimality."""
import argparse
import hashlib
import json
import lzma
import subprocess
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from geometry import Geometry, Index, from_word, triples

def jsonrows(path):
    with path.open(encoding='ascii') as f:
        yield from map(json.loads,f)

def load_catalogue(path,n):
    data = path.read_bytes()
    if path.suffix=='.xz':
        data=lzma.decompress(data)
    collection={}
    index=Index()
    pairs=set(combinations(range(n),2))
    for i,word in enumerate(data.decode('ascii').splitlines()):
        assert len(word)==len(triples(n)) and set(word)<={'0','*'}
        supported={pair for t,s in zip(triples(n),word) if s=='*' for pair in combinations(t,2)}
        if supported!=pairs:
            continue
        g=from_word(word,n)
        collection[i]=g
        index.add(i,g)
    return collection,index

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('catalogues','parents','weight10','weight11','dense','long','cubic','pencil','comparison','out'):
        p.add_argument('--'+arg,type=Path,required=True)
    a=p.parse_args()
    catalogs,index={},{}
    for n in (7,8,9,10):
        path=a.catalogues/(f'r03n{n:02d}.txt'+('.xz' if n==10 else ''))
        catalogs[n],index[n]=load_catalogue(path,n)
    assert [len(catalogs[n]) for n in (7,8,9,10)]==[23,68,383,5249]
    status=defaultdict(Counter)
    keys=defaultdict(list)
    def record(word,key,degree):
        i=index[10].find(from_word(word,10))
        status[i][degree]+=1
        if degree>1:
            keys[i].append(key)
    for path in (a.weight10,a.weight11):
        for r in jsonrows(path):
            degree=0 if r['field']=='nonreal' else 1 if r['field']=='rational' else 2
            record(r['word'],r['key'],degree)
    cubic_keys=set(json.loads(a.cubic.read_text())['cubic'])
    for r in jsonrows(a.dense):
        record(r['word'],r['key'],1 if r['rational'] else 3 if r['key'] in cubic_keys else 2)
    for r in jsonrows(a.long):
        cmd="const a=require(process.argv[1]).algebra(10);console.log(a.classify(a.decode(process.argv[2]),false).key)"
        key=subprocess.check_output(['node','-e',cmd,str(a.pencil.resolve()),r['word']],text=True).strip()
        record(r['word'],key,{'rational':1,'nonreal':0,'quadratic':2}[r['field']])
    irr={i:min(d for d in tally if d>0) for i,tally in status.items() if any(d>1 for d in tally)}
    for i,degree in irr.items():
        assert set(status[i])-{0}=={degree}
    external=json.loads(a.comparison.read_text())
    matched=set()
    for row in external['shapes']:
        g=Geometry(10,row['rich_lines'])
        i=index[10].find(g)
        assert i not in matched
        matched.add(i)
        assert sorted(row['keys'])==sorted(keys[i]) and len(row['degrees'])==1, (i,row['keys'],keys[i],row['degrees'])
        assert int(next(iter(row['degrees'])))==irr[i]
    assert matched==set(irr)
    small_real={7:set(),8:set(),9:set()}
    # Distinct signed parents can have the same underlying incidence pattern.
    seen_words={}
    perles=None
    with a.parents.open() as f:
        for i,line in enumerate(f):
            word=line.strip()
            z=word.replace('-','+')
            if z not in seen_words:
                seen_words[z]=index[9].find(from_word(word,9))
            label=seen_words[z]
            small_real[9].add(label)
            if i==456115:
                perles=label
    assert perles is not None
    for n in (9,8):
        for i in small_real[n]:
            for j in range(n):
                g=catalogs[n][i].delete(j)
                if len(g.zeros)<len(triples(n-1)):
                    small_real[n-1].add(index[n-1].find(g))
    deletions={i:[index[9].find(g.delete(j)) for j in range(10)
                  if len(g.delete(j).zeros)<len(triples(9))] for i,g in catalogs[10].items()}
    minimal_q=sorted(i for i in irr if perles not in deletions[i])
    assert Counter(irr[i] for i in minimal_q)=={2:19,3:10}
    out={'signed_degree_classes':{d:sum(status[i][d] for i in irr if irr[i]==d) for d in (2,3)},
         'irrational_matroids':dict(sorted(irr.items())), 'minimal_irrational_ten':minimal_q,
         'perles_nine_source_index':perles,
         'nonreal_small_ids':{n:sorted(set(catalogs[n])-v) for n,v in small_real.items()},
         'ten_with_nonreal_deletion':sorted(i for i,s in deletions.items() if set(s)-small_real[9])}
    a.out.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print('Minimum degree in unsigned catalogue:', Counter(irr.values()))
    print('Signed classes by degree:',out['signed_degree_classes'])
    print('Nonreal counts at 7,8,9:', {n:len(v) for n,v in out['nonreal_small_ids'].items()})
    print('Ten-point matroids with a nonreal deletion:',len(out['ten_with_nonreal_deletion']))

if __name__=='__main__':
    main()
