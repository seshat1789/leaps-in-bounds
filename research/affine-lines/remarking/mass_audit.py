"""Audit the entire frozen incidence mass transcript independently of its accumulator."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
from itertools import combinations
import argparse,json,struct
def run(cache):
    manifest=cache/'manifest/manifest.json';data=json.loads(manifest.read_text())
    weights=Counter();extra={}
    for path in data['masks']+[{'path':None,'sha256':data['additional_sha256']}]:
        raw=(cache/path['path'] if path['path'] else manifest.parent/data['additional']).read_bytes()
        assert sha256(raw).hexdigest()==path['sha256']
        for k,w in struct.iter_unpack('<Qq',raw):
            assert w>0
            weights[k]+=w
            if path["path"] is None:extra[k]=w
    totals=defaultdict(Counter)
    colors={}
    for part in sorted((cache/'incidence-canonical-cache').glob('*.jsonl')):
        for line in part.open():
            key,H,orbit,parts=json.loads(line)
            if parts:
                colors[H]={c:d for c,d in parts}
                masks=list(colors[H])
                assert sum(masks)==1023 and all(not (x&y) for x,y in combinations(masks,2))
            if key in weights:
                amount=weights.pop(key)
                totals[H][orbit]+=amount
    assert not weights
    triples=list(combinations(range(10),3))
    by_flat=Counter();short=Counter();st=Counter()
    def key(d):
        return sum(x<<(6*i) for i,x in enumerate(sorted(d,reverse=True)))
    for H,obs in totals.items():
        degree=Counter()
        for i,t in enumerate(triples):
            if H&(1<<i):degree.update(combinations(t,2))
        L=2+max(degree.values(),default=0)
        coarse=key([d for o,d in colors[H].items() for _ in range(o.bit_count())])
        for orbit in colors[H]:
            need=0
            for source,amount in obs.items():
                denominator=144*source.bit_count()
                need=max(need,(orbit.bit_count()*amount+denominator-1)//denominator)
            by_flat[L]+=need
            st[coarse,colors[H][orbit]]+=need
            if L in (3,4):short[coarse,colors[H][orbit]]+=need
    reference=json.loads((cache/'result.json').read_text())['incidence_canonical']
    assert dict(sorted(by_flat.items()))=={int(k):v for k,v in reference['by_largest_flat'].items()}
    assert len(totals)==reference['incidence_types']
    raw=Counter();ordn=Counter()
    for path in (cache/'blocks').glob('*.txt'):
        with path.open() as f:
            next(f)
            for row in f:
                h,c,w,o=row.split();bucket=int(h,16),int(c)
                raw[bucket]+=int(w);ordn[bucket]+=int(o)
    # This pinned final manifest has 206 additional Perles cells in 49 zero masks.
    assert len(extra)==49 and sum(extra.values())==206*72
    templates=(cache/'templates.txt').read_text().splitlines();i=next(iter(extra))>>36
    assert all(k>>36==i for k in extra)
    old=[(a,b,c) for c in range(2,9) for b in range(1,c) for a in range(b)]
    pairs=[(a,b,9) for b in range(1,9) for a in range(b)]
    local=Counter()
    for k,w in extra.items():
        d=[0]*10
        tri=[t for t,x in zip(old,templates[i]) if x=='0']+[t for j,t in enumerate(pairs) if k>>j&1]
        for t in tri:
            for x in t:d[x]+=1
        local[key(d),d[9]]+=w//72
    for b,n in local.items():raw[b]+=72*n;ordn[b]+=(n+1)//2
    lng=Counter()
    for row in (Path(__file__).parent/'long-buckets.txt').read_text().splitlines():
        h,c,n=row.split();lng[int(h,16),int(c)]=int(n)
    merged=0
    for h in {h for h,c in set(raw)|set(lng)|set(st)}-{0}:
        mult=Counter((h>>(6*j))&63 for j in range(10))
        for c,n in mult.items():
            coarse=max((n*raw[h,e]+144*m-1)//(144*m) for e,m in mult.items())
            merged+=max(coarse,ordn[h,c],st[h,c],short[h,c]+lng[h,c])
    final=merged+3111341+1
    assert final==json.loads((cache/'result.json').read_text())['recommended_lower']
    return {'independent_combined_lower':final,'distinct_incidence_structures' :len(totals),'by_largest_flat':dict(sorted(by_flat.items()))}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cache',type=Path)
    print(json.dumps(run(p.parse_args().cache),indent=2))
