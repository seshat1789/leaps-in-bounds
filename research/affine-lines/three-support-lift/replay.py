"""Refine certified affine-line and planar order-type bounds using complete field sectors."""
import argparse
import hashlib
import itertools
import json
import shutil
import sqlite3
import subprocess
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from math import ceil
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEX = list(itertools.combinations(range(10), 3))
COLEX = sorted(LEX, key=lambda t: t[::-1])
BASE_SHA = '64d63e12314eba56c77db6a34e1cabf1b5cbcc5549e6fd3eada439ab3f463737'

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def rows(path):
    with path.open(encoding='utf-8') as stream:
        return [json.loads(line) for line in stream if line.strip()]

def write(path, data):
    path.write_bytes((json.dumps(data, indent=2)+'\n').encode())

def triples(key):
    return [t for i,t in enumerate(LEX) if key >> i & 1]

@lru_cache(maxsize=None)
def sizes(key):
    lines = defaultdict(set)
    for t in triples(key):
        for pair in itertools.combinations(t, 2):
            lines[pair].update(t)
    return tuple(sorted(map(len, set(map(frozenset, lines.values())))))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(cfg, output, independent):
    output.mkdir(parents=True, exist_ok=True)
    lib, four, remark = (cfg[k] for k in ('transfer_library','four_lift','remarking'))
    sys.path[:0] = [str(lib),str(four),str(remark)]
    from structure import canon
    from calibrate import read_blocks, encode, decode
    from aggregate import endpoints
    from isolate_counts import refined
    import transfer
    @lru_cache(maxsize=None)
    def canonical(zeroes):
        return canon([COLEX[i] for i in zeroes])[0]
    def incidence(word):
        return canonical(tuple(i for i,c in enumerate(word) if c=='0'))
    prior_table = cfg['base_cache']/'updated-masses.tsv'
    assert sha(prior_table)==BASE_SHA
    old = {int(k,16):Fraction(int(n),int(d)) for k,n,d in
           (s.split() for s in prior_table.read_text().splitlines())}
    sector = defaultdict(list)
    shapes = set()
    seen = set()
    weights = set()
    for path, ref in cfg['fields']:
        rr = rows(path)
        partition = defaultdict(list)
        counts = set()
        for row in rr:
            key = row['key']
            assert key not in seen
            seen.add(key)
            k = incidence(row['word'])
            shapes.add(k)
            counts.add(sum(n-2 for n in sizes(k)))
            partition[row['field']].append(row)
            if row['field']!='nonreal':
                sector[k].append(row)
        assert len(counts)==1 and weights.isdisjoint(counts)
        weights.update(counts)
        check = {}
        for label, rs in sorted(partition.items()):
            fields = ('key','g','marks','F','orbits')
            payload = ''.join(' '.join(str(r[f]) for f in fields)+'\n'
                              for r in sorted(rs,key=lambda r:r['key']))
            check[label] = dict(classes=len(rs),markings=sum(r['marks'] for r in rs),
                                chamberOrbits=sum(r['orbits'] for r in rs),
                                sha256=hashlib.sha256(payload.encode('ascii')).hexdigest())
        assert check==load(ref)
    compact = {}
    compact_orbits = 0
    for summary_file in cfg.get('compact', []):
        summary = load(summary_file)
        weight = summary['weight']
        assert weight <= 9 and weight not in weights
        weights.add(weight)
        for key,row in summary['shapes'].items():
            k = int(key,16)
            assert k not in shapes and sum(n-2 for n in sizes(k)) == weight
            shapes.add(k)
            compact[k] = row
            compact_orbits += row['chambers']
    # Add only whole incidence shapes outside the exact whole-weight sectors.
    partial = load(HERE/'selected.json')
    for key,v in partial.items():
        k=int(key,16)
        assert k not in shapes and len(sizes(k))>2 and sum(x-2 for x in sizes(k))<8
        shapes.add(k)
        compact[k]=v
    dense_real = rows(cfg['dense_real'])
    dense_ref = load(cfg['dense_full'])
    assert len(dense_real)==91
    for r in dense_real:
        k = incidence(r['word'])
        assert k==int(r['shape'],16) and sum(n-2 for n in sizes(k))>=12 and max(sizes(k))<=4
        assert r['key'] not in seen
        seen.add(r['key'])
        shapes.add(k)
        sector[k].append(dict(r,field='rational' if r['rational'] else 'irrational'))
    per_keys = set(load(cfg['perles_geometry'])['real_keys'])
    perles = [r for r in rows(cfg['perles_types']) if r['key'] in per_keys]
    assert len(perles)==len(per_keys)==111
    per_mass = Counter()
    for r in perles:
        k = incidence(r['word'])
        assert sum(n-2 for n in sizes(k))>=10
        per_mass[k] += Fraction(1,r['g'])
    # For rational transfers start from the same rational witnesses and remove
    # at most the entire independently enumerated Perles mass in each old shape.
    tables = {}
    for field in ('real','rational'):
        table = {k:max(0,v-(per_mass[k] if field=='rational' else 0)) for k,v in old.items()}
        for k in shapes:
            value = sum((Fraction(1,r['g']) for r in sector[k]
                         if field=='real' or r['field']=='rational'),Fraction())
            if k in compact:
                value = Fraction(compact[k]["mass"])
            assert value>=table.get(k,0)
            table[k]=value
        tables[field]=table
    keys = sorted({k for m in tables.values() for k,v in m.items() if v>0},
                  key=lambda k:(k not in old,k))
    def write_table(path,values):
        path.write_bytes(''.join(f'{k:x} {v.numerator} {v.denominator}\n'
                                 for k,v in values).encode('ascii'))
    # The published transfer builds a memoized unit table. Appending new keys
    # last ensures its final transaction includes every previously absent key.
    write_table(output/'baseline-masses.tsv',((k,1) for k in keys))
    if not (output/'transfer.sqlite').exists():
        shutil.copyfile(cfg['base_cache']/'transfer.sqlite',output/'transfer.sqlite')
    transfer.LIFT=output
    transfer.build(output)
    with sqlite3.connect(output/'transfer.sqlite') as db:
        assert {int(k,16) for k, in db.execute('select shape from parents')}==set(keys)
    uniq = {r['key']:r for rs in sector.values() for r in rs}
    uniq.update((r['key'],r) for r in perles)
    label_input = output/'marked-input.jsonl'
    with label_input.open('w',encoding='utf-8',newline='\n') as f:
        for r in uniq.values():
            print(json.dumps({k:r[k] for k in ('key','word','g','marks')}),file=f)
    degree_file = output/'mark-degrees.json'
    subprocess.run(['node',HERE/'degrees.cjs',label_input,degree_file,cfg['pencil']],check=True)
    degrees = load(degree_file)
    exact_old = {int(r['canonical_key'],16):r['real_markings'] for r in load(lib/'shape-inputs.json')}
    exact_old.update((int(r['key'],16),r['markings']) for r in load(four/'certified.json'))
    long = Counter()
    for line in (remark/'long-buckets.txt').read_text().splitlines():
        h,c,n=line.split()
        long[int(h,16),int(c)]=int(n)
    assert sum(long.values())==3280299
    weighted,ordinary,done,_ = read_blocks(cfg['remark_blocks'])
    assert len(done)==460777
    order_prior = load(cfg['order_baseline'])
    order_old = Counter()
    for r in order_prior['buckets']:
        order_old[sum(s-2 for s in r['sizes'])]+=r['lower']
    assert 1+sum(order_old.values())==3721254499
    result = {}
    bucket_tables = {}
    for field in ('real','rational'):
        rational=field=='rational'
        table={k:Fraction(tables[field].get(k,0)) for k in keys}
        table_path=output/(field+'-masses.tsv')
        write_table(table_path,sorted(table.items()))
        direct=endpoints(output,table)
        isolates=refined(output,table)
        bucket_tables[field]=isolates
        if independent:
            from audit_isolate import audit
            independent_bins=audit(output,table_path)
            for n in (12,13):
                assert {str(k):x for k,x in independent_bins[n].items()}==isolates[f'n{n-1}_buckets']
        colored = Counter(long)
        for r in perles:
            if rational and max(sizes(incidence(r['word'])))>=5:
                ds=[sum(i in t for t,sg in zip(COLEX,r['word']) if sg=='0') for i in range(10)]
                colored.subtract((encode(ds),c) for c in degrees[r['key']])
        whole = Counter()
        for k,m in table.items():
            if not k or not m or max(sizes(k))>=5:
                continue
            edges=triples(k)
            ds=[sum(i in t for t in edges) for i in range(10)]
            h=encode(ds)
            if k in compact:
                for c, count in compact[k]["mark_degrees"].items():
                    colored[h,int(c)] += count
            elif k in shapes:
                for r in sector[k]:
                    if not rational or r['field']=='rational':
                        colored.update((h,c) for c in degrees[r['key']])
            elif k in exact_old:
                whole[h]+=exact_old[k]
            else:
                code,orbit=canon(edges)
                assert code==k
                for mask in set(orbit):
                    colored[h,ds[orbit.index(mask)]]+=ceil(mask.bit_count()*m)
        independent_nine=3111342+sum(colored.values())+sum(whole.values())
        gain=0
        for h in {h for h,c in weighted}:
            if h==0 or h in whole:
                continue
            mult=Counter(decode(h))
            mass=max(Fraction(weighted[h,c],144*n) for c,n in mult.items())
            gain+=sum(max(0,ordinary[h,c]-colored[h,c],ceil(n*mass)-colored[h,c])
                      for c,n in mult.items())
        chosen = [r for c in sector.values() for r in c if not rational or r['field']=='rational']
        long_dense=dense_ref['long']['rational'][2]+(0 if rational else dense_ref['long']['irrational'][2])
        order = 1+compact_orbits+sum(v for k,v in order_old.items() if k not in weights and k<12)+sum(r['orbits'] for r in chosen)+long_dense
        from order_gain import correction
        order += correction(order_prior,partial)
        result[field] = dict(lines=[independent_nine+gain,direct['lower'][0],
                                     max(direct['lower'][1],isolates['n11']),
                                     max(direct['lower'][2],isolates['n12'])],
                             ten_point_order_types=order,degree_colour_gain=gain,
                             table_sha256=sha(table_path),shape_rows=len(keys))
    from nonrational import nonrational
    irr={r['key']:r for rs in sector.values() for r in rs if r['field']!='rational'}
    irr.update((r['key'],r) for r in perles)
    mass=Counter()
    for r in irr.values():mass[incidence(r['word'])]+=Fraction(1,r['g'])
    upper=[load(cfg['real_sector_upper'])[str(n)]['upper'] for n in (10,11,12)]
    other, bucket_tables['irrational']=nonrational(output,mass,upper,independent)
    other['ten_projective'] = len(irr)
    other['nine_markings'] = sum(r['marks'] for r in irr.values())
    other['ten_point_order_types'] = sum(r['orbits'] for r in irr.values())
    other['nine_rational_upper'] = load(cfg['obstruction_upper'])['upperAfter']-other['nine_markings']
    other['ten_point_rational_upper'] = load(cfg['order_reference'])['upper']-other['ten_point_order_types']
    real=result['real']['lines']
    rat=result['rational']['lines']
    for i,low in enumerate(other['irrational_marked_lower'],1):
        real[i]=max(real[i],rat[i]+low)
    for n,general in ((11,45438888366),(12,6081237892790)):
        field_bins={f:t[f'n{n}_buckets'] for f,t in bucket_tables.items()}
        mix=sum(max(v,field_bins['rational'][key]+field_bins['irrational'][key]) for key,v in field_bins['real'].items())
        real[n-9]=max(real[n-9],mix+general)
    result['irrational_transfer']=other
    write(output/'reference.json',result)
    print(json.dumps(result,indent=2))
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--independent',action='store_true')
    args=parser.parse_args()
    base=args.paths.resolve().parent
    cfg={k:((base/v).resolve() if k not in ('fields','compact') else [(base/x).resolve() for x in v] if k=='compact' else [[(base/x).resolve() for x in pair] for pair in v])
         for k,v in load(args.paths).items()}
    run(cfg,args.output.resolve(),args.independent)
if __name__=='__main__':
    main()

