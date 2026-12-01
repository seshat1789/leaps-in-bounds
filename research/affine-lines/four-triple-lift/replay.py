"""Refine the frozen affine-line lift using certified four-zero and two-flat strata."""
import argparse,hashlib,json,sys
from collections import Counter
from fractions import Fraction
from math import ceil
from pathlib import Path
HERE=Path(__file__).parent.resolve()
PREVIOUS_SHA='5e9aadd06e5d73ebdc8d74c5fdc203fb622b997c43d3d9573ace9d40c76377c9'
def h(data):return hashlib.sha256(data).hexdigest()
def run(a):
    prev=a.previous.resolve();cache=a.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(prev))
    from aggregate import endpoints
    from extract_degrees import extract,pack
    from structure import canon
    from transfer import build
    prior_ref=json.loads((prev/'reference.json').read_text())
    if prior_ref['lower'][0]!=868501384 or prior_ref['table_sha256']!=PREVIOUS_SHA:raise ValueError('different base lift')
    from isolate_counts import refined
    src=a.previous_table.resolve()
    data=src.read_bytes()
    if h(data)!=PREVIOUS_SHA:raise ValueError('different base masses')
    masses={int(k,16):Fraction(int(n),int(d)) for k,n,d in (r.split() for r in data.decode().splitlines())}
    strata=json.loads((HERE/'certified.json').read_text())
    observations=json.loads((HERE/'observations.json').read_text())
    if a.remark_cache and extract(a.remark_cache,strata)!=observations:raise ValueError('baseline observations changed')
    unique_degrees={};old_double=exact_double=exact_four=0;seen=set()
    for r in strata:
        edges=r['edges'];degree=Counter(i for t in edges for i in t)
        ds=sorted([degree[i] for i in range(10)],reverse=True)
        if ds!=r['degrees'] or len(edges)!=r['group']:raise ValueError('different incidence degrees')
        key=canon(map(tuple,edges))[0]
        if key in seen or f'{key:x}'!=r['key']:raise ValueError('duplicate or invalid incidence code')
        seen.add(key)
        group={int(g):int(n) for g,n in r['orders'].items()}
        if sum(group.values())!=r['projective']:raise ValueError('different group coverage')
        new=sum(Fraction(n,g) for g,n in group.items())
        if new!=Fraction(r['mass']) or new<masses[key]:raise ValueError('incorrect reciprocal symmetry mass')
        masses[key]=new
        dskey=pack(ds);o=observations[f'{dskey:x}'];m=Counter(ds)
        prev_mass=max(Fraction(o[str(c)][0],144*n) for c,n in m.items())
        old=sum(max(ceil(prev_mass*n),*o[str(c)][1:]) for c,n in m.items())
        if r['group']==4:
            unique_degrees[dskey]=old;exact_four+=r['markings']
        else:
            old_double+=old;exact_double+=r['markings']
    if len(seen)!=19:raise ValueError('missing incidence class')
    # The old lift had already replaced the four-star and lone-four-line buckets.
    prev_items=json.loads((prev/'shape-inputs.json').read_text())
    applied=[r for r in prev_items if len(r['triangles'])==4]
    if len(applied)!=2:raise ValueError('previous four-zero coverage')
    base_four=sum(unique_degrees.values())+sum(r['real_markings']-r['previous_markings'] for r in applied)
    nine=prior_ref['nine']+exact_four-base_four+exact_double-old_double
    out=''.join(f'{key:x} {w.numerator} {w.denominator}\n' for key,w in masses.items()).encode()
    (cache/'updated-masses.tsv').write_bytes(out);build(cache)
    lift=endpoints(cache,masses)
    split=refined(cache,masses);best=[lift["lower"][0],max(lift["lower"][1],split["n11"]),max(lift["lower"][2],split["n12"])]
    result=dict(nine=nine,base_four=base_four,exact_four=exact_four,base_two_flat=old_double,exact_two_flat=exact_double,
                dimensions=lift,isolate_buckets=split,lower=[nine,*best],table_sha256=h(out))
    result=json.loads(json.dumps(result));(cache/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    if result!=json.loads((HERE/'reference.json').read_text()):raise ValueError('different endpoint')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--previous',type=Path,required=True);p.add_argument('--previous-table',type=Path,required=True)
    p.add_argument('--cache',type=Path,required=True);p.add_argument('--remark-cache',type=Path)
    print(json.dumps(run(p.parse_args()),indent=2))

