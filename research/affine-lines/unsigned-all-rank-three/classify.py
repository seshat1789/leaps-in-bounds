"""Classify all rank-three MMIB records, including loops and parallel classes."""
import argparse,csv,hashlib,itertools,json,lzma,math
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
from geometry import Geometry, Index, from_word, triples

def parts(word,n):
    ts=triples(n)
    bases=[tr for tr,c in zip(ts,word) if c=='*']
    assert len(ts)==len(word) and set(word)<=set('0*') and bases
    used=set(itertools.chain.from_iterable(bases))
    pairs={pair for tr in bases for pair in itertools.combinations(tr,2)}
    blocks=[]
    for i in sorted(used):
        if any(i in b for b in blocks):continue
        blocks.append(tuple(j for j in sorted(used) if j==i or tuple(sorted((i,j))) not in pairs))
    assert set(itertools.chain.from_iterable(blocks))==used and sum(map(len,blocks))==len(used)
    rep={lab:b for b,g in enumerate(blocks) for lab in g}
    reduced={tuple(sorted(rep[i] for i in b)) for b in bases}
    small=''.join('*' if tr in reduced else '0' for tr in triples(len(blocks)))
    for tr,c in zip(ts,word):
        assert (set(tr)<=used and tuple(sorted(rep[i] for i in tr)) in reduced)==(c=='*')
    return n-len(used),blocks,small

def group(n,word,colors):
    edges={q for q,s in zip(triples(n),word) if s=='0'}
    labels=tuple(range(n));inc=[[tuple(j for j in t if j!=i) for t in edges if i in t] for i in labels]
    while True:
        profiles=[(colors[i],tuple(sorted(tuple(sorted((colors[a],colors[b]))) for a,b in inc[i]))) for i in labels]
        palette={p:j for j,p in enumerate(sorted(set(profiles)))}
        c=[palette[p] for p in profiles]
        if len(set(c))==len(set(colors)):break
        colors=c
    twins=[]
    for i in labels:
        def equal(j):
            return c[i]==c[j] and all(((tuple(sorted((i,a,b))) in edges)==(tuple(sorted((j,a,b))) in edges)) for a,b in itertools.combinations(set(labels)-{i,j},2))
        twins.append(next((j for j in range(i) if equal(j)),i))
    domains=[[j for j in labels if c[j]==c[i]] for i in labels]
    order=sorted(labels,key=lambda i:(len(domains[i]),-len(inc[i]),i));mapping={}
    constraints=[[(a,b,tuple(sorted((a,b,i))) in edges) for a,b in itertools.combinations(order[:p],2)] for p,i in enumerate(order)]
    def walk(k,avail):
        if k==n:return 1
        i=order[k];groups=defaultdict(list)
        for j in domains[i]:
            if (avail>>j)&1:groups[twins[j]].append(j)
        ans=0
        for js in groups.values():
            j=js[0]
            if any((tuple(sorted((mapping[a],mapping[b],j))) in edges)!=v for a,b,v in constraints[k]):continue
            mapping[i]=j;ans+=len(js)*walk(k+1,avail^(1<<j))
        return ans
    return walk(0,(1<<n)-1)

def read_tsv(p):return {int(r['catalogue_index']):r for r in csv.DictReader(p.open(),delimiter='\t')}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['catalogue','field_status','characteristics','output']:p.add_argument(name,type=Path)
    p.add_argument('--small',type=Path,required=True,help='Directory with original MMIB rank-three catalogues at sizes 3 through 9')
    a=p.parse_args();a.output.mkdir(exist_ok=True,parents=True)
    words=lzma.decompress(a.catalogue.read_bytes()).decode().splitlines();fields=read_tsv(a.field_status);primes=read_tsv(a.characteristics)
    assert len(words)==10037 and len(fields)==5249 and set(fields)==set(primes)
    lookup=Index()
    for i in fields:lookup.add(i,from_word(words[i],10))
    @lru_cache(None)
    def generic(m,small):
        g=from_word(small,m)
        return lookup.find(Geometry(10,g.lines))
    F=['all','Q','R','C','some','char2','char3','char5','char7plus']
    def categories(i):
        s=fields[i]['characteristic_zero_status'];cp=primes[i]
        ps=set(map(int,filter(None,cp['primes'].split(','))));assert ps<={2,3,5}
        cof=cp['kind']=='all_except';assert cof or cp['kind']=='only'
        q=s=='rational';r=q or s.startswith('real-');c=r or s=='complex-nonreal';assert c==cof
        return [f for f,v in zip(F,[True,q,r,c,c or bool(ps)]+[(t in ps)!=cof for t in [2,3,5,7]]) if v]
    allcounts={n:{k:Counter() for k in ['simple_types','nonsimple_types','labelled_simple','labelled_nonsimple']} for n in range(3,11)}
    opt={};direct={}
    for n in range(3,10):
        store=Index();src=(a.small/f'r03n0{n}.txt').read_text().splitlines();counts=Counter()
        for id0,word in enumerate(src):
            loops,blocks,short=parts(word,n);m=len(blocks)
            if m==n:store.add(id0,from_word(short,n))
            padded=generic(m,short)
            for f in categories(padded):counts[n==m,f]+=1
        opt[n]=store;direct[n]=counts
    rows=(a.output/'ten-rows.tsv').open('w',newline='\n');print('index\tloops\tparallel_block_sizes\tsimplification_size\tsimplification_original_index\tgeneric_ten_index\taut_group\tfields',file=rows)
    for i,word in enumerate(words):
        loops,blocks,small=parts(word,10);m=len(blocks);j=generic(m,small);cats=categories(j)
        if m==10:assert i==j
        sizes=tuple(map(len,blocks))
        g=group(m,small,sizes)*math.prod(math.factorial(s) for s in sizes)
        g10=g*math.factorial(loops)
        assert group(10,word,[0]*10)==g10
        smid=i if m==10 else opt[m].find(from_word(small,m)) if m in opt else ''
        print(i,loops,','.join(map(str,sizes)),m,smid,j,g10,','.join(cats),sep='\t',file=rows)
        for n in range(max(3,10-loops),11):
            simple=n==m;labelled=math.factorial(n)//(g*math.factorial(n-10+loops))
            assert math.factorial(n)%(g*math.factorial(n-10+loops))==0
            rec=allcounts[n]
            for f in cats:
                rec['simple_types' if simple else 'nonsimple_types'][f]+=1
                rec['labelled_simple' if simple else 'labelled_nonsimple'][f]+=labelled
    rows.close()
    @lru_cache(None)
    def stir(n,m):
        if n==0:return int(m==0)
        if m==0:return 0
        return stir(n-1,m-1)+m*stir(n-1,m)
    for n,r in allcounts.items():
        for f in F:
            mult=sum(stir(n+1,m+1)*allcounts[m]['labelled_simple'][f] for m in range(3,n+1))
            assert mult==r['labelled_simple'][f]+r['labelled_nonsimple'][f],(n,f)
    for n,counts in direct.items():
        for f in F:
            assert allcounts[n]['simple_types'][f]==counts[True,f] and allcounts[n]['nonsimple_types'][f]==counts[False,f]
    oeis={3:2,4:6,5:32,6:353,7:8390,8:433039,9:50166354,10:13480967630}
    assert all(allcounts[n]['labelled_simple']['all']+1==v for n,v in oeis.items())
    assert allcounts[10]['labelled_simple']['all']==13480967629
    (a.output/'counts.json').write_text(json.dumps(allcounts,indent=2)+'\n');print(json.dumps(allcounts[10],indent=2))
if __name__=='__main__':main()
