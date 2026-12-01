"""Replay the refined nine- through twelve-line lower bounds."""
import argparse,hashlib,json
from collections import Counter
from fractions import Fraction
from math import ceil
from pathlib import Path
from aggregate import endpoints
from extract_degrees import extract,pack
from structure import canon
from transfer import build
HERE=Path(__file__).parent.resolve()
def table(path):
    data={}
    for line in path.read_text().splitlines():
        k,a,b=line.split();k=int(k,16);w=Fraction(int(a),int(b))
        if k in data or w<=0:raise ValueError('invalid mass record')
        data[k]=w
    return data
def write_table(table_,dest):
    dest.write_bytes(''.join(f'{k:x} {w.numerator} {w.denominator}\n' for k,w in table_.items()).encode())
def run(cache,remark=None):
    rows=json.loads((HERE/'shape-inputs.json').read_text())
    observed=json.loads((HERE/'degree-observations.json').read_text())
    if remark and extract(remark,rows)!=observed:raise ValueError('degree observations differ')
    baseline=table(HERE/'baseline-masses.tsv');masses=baseline.copy()
    long=table(HERE/'long-masses.tsv')
    if len(long)!=316:raise ValueError('long-flat source coverage')
    for k,w in long.items():
        if w<baseline[k]:raise ValueError('exact mass below old lower bound')
        masses[k]=w
    known=set(long);nine=826986303;prior={};new={}
    for row in rows:
        k=int(row['canonical_key'],16);tris=row['triangles'];name=row['shape']
        if canon(map(tuple,tris))[0]!=k or k in known:raise ValueError('wrong or duplicated incidence code')
        known.add(k);degs=Counter(x for t in tris for x in t)
        degrees=sorted([degs[i] for i in range(10)],reverse=True)
        if degrees!=row['degrees']:raise ValueError('wrong degrees')
        colors=Counter(degrees);obs=observed[f'{pack(degrees):x}']
        mass=max(Fraction(obs[str(c)][0],144*n) for c,n in colors.items())
        prev=sum(max(ceil(mass*n),*obs[str(c)][1:]) for c,n in colors.items())
        m=Fraction(row['real_mass']);count=row['real_markings']
        if sum(Fraction(n,int(g)) for g,n in row['group_orders'].items())!=m:raise ValueError('incompatible signed group histogram')
        if prev!=row['previous_markings'] or count<prev or m<baseline[k]:raise ValueError('incompatible replacement')
        prior[name]=prev;new[name]=count;nine+=count-prev;masses[k]=m
    cache.mkdir(parents=True,exist_ok=True)
    write_table(masses,cache/'updated-masses.tsv')
    build(cache)
    stored=json.loads((HERE/'baseline-reference.json').read_text())
    old=endpoints(cache,baseline)
    if list(old['lower'])!=stored['strongestLower'] or old['mass']!=stored['mass'] or old['terms'][:3]!=stored['raw'] or old['buckets']!=stored['childInvariantBuckets']:raise ValueError('baseline endpoint mismatch')
    if [old['terms'][3]+45438888366,old['terms'][4]+6081237892790,old['terms'][5]+6081237892790]!=[stored['n11RemarkFace'],stored['n12TrailingFace'],stored['n12RemarkTwoFaces']]:raise ValueError('baseline auxiliary branches')
    lift=endpoints(cache,masses)
    result=dict(nine=nine,previous=prior,exact=new,upper_dimensions=lift,lower=[nine,*lift['lower']],table_sha256=hashlib.sha256((cache/'updated-masses.tsv').read_bytes()).hexdigest())
    # JSON-normalize tuples before comparing.
    result=json.loads(json.dumps(result))
    (cache/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    expected=json.loads((HERE/'reference.json').read_text())
    if result!=expected:raise ValueError('different refined endpoint')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path,required=True);p.add_argument('--remark-cache',type=Path)
    a=p.parse_args();print(json.dumps(run(a.cache,a.remark_cache),indent=2))


