"""Advance ten-point incidence mass through all guaranteed edges, faces and ordinary vertices."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import argparse,hashlib,json,math,time
GP=(458563912,45438888365,6081237892789)
def ceil(x):
    return -(-x.numerator//x.denominator)
def tuples(c,v):
    s=c+v
    return (s,s*s-v,s*s*s-3*s*v+2*v)

def geometry(n,multiple,builder=False):
    """multiple consists of the label bit masks of all lines containing >=3 labels."""
    bits=[1<<i for i in range(n)]
    members=lambda m:[i for i,b in enumerate(bits) if b&m]
    through=[[] for i in range(n)];pairs={bits[i]|bits[j] for i,j in combinations(range(n),2)}
    for mask in multiple:
        v=members(mask)
        for i in v:through[i].append(mask)
        for i,j in combinations(v,2):pairs.remove(bits[i]|bits[j])
    joins=tuple(sorted(pairs))+tuple(multiple)
    pin=sum(bits[i] for i in range(n) if len(through[i])>1)
    fixed=set(multiple)|{k for k in pairs if k&pin==k}
    deg=[n-1-sum(s.bit_count()-2 for s in inc) for inc in through]
    bypoint=[[k for k in fixed if k&b] for b in bits]
    dp={0:0}
    def matching(mask):
        if mask not in dp:
            first=mask&-mask
            dp[mask]=max([matching(mask^first)]+[1+matching(mask^j) for j in bypoint[first.bit_length()-1] if j&mask==j])
        return dp[mask]
    totaljoins=len(joins);ds=sum(deg)
    D=math.comb(totaljoins,2)-sum(math.comb(g,2) for g in deg)
    # 420 suffices through 12 old labels: k<=6 requires choose(6,2)=15.
    Q=420;v=e=f=0;bad=0;uncertain=set();free=(1<<n)-1
    edge_discounts=Counter()
    for a,b in combinations(sorted(fixed),2):
        if a&b:continue
        k=matching(free^a^b)+2
        if k<=2:continue
        uncertain.add((a,b))
        bad+=1
        v+=Q//math.comb(k,2);e+=2*Q//(k-1);f+=2*Q//k
        for line in (a,b):edge_discounts[line]+=Q-Q//(k-1)
    base=D-bad
    vertex=base+(v+Q-1)//Q
    edge=ds+2*base+(e+Q-1)//Q
    face=1+ds-n+base+(f+Q-1)//Q
    sing=sum(not x for x in through)
    if not builder:return face,edge,vertex,totaljoins,ds,sing
    faces_edges_vertices=[((0,),face)]
    # Each old point on a secant is one vertex there. Distinct other secants
    # sharing an old point are counted by the pencil degree of that point.
    for a in joins:
        pts=members(a)
        exterior=totaljoins-1-sum(deg[i]-1 for i in pts)
        lower=len(pts)+exterior-edge_discounts[a]//Q
        faces_edges_vertices.append(((a,),lower))
    for a,b in combinations(sorted(joins),2):
        if not a&b and (a,b) not in uncertain:
            faces_edges_vertices.append(((a,b),1))
    return faces_edges_vertices

def initial(table):
    sources=[]
    seen=set()
    triples=list(combinations(range(10),3))
    for line in table.read_text().splitlines():
        shape,num,den=line.split()
        shape=int(shape,16)
        if shape in seen or shape>>120:
            raise ValueError("Duplicate or invalid incidence code")
        seen.add(shape)
        mass=Fraction(int(num),int(den))
        if mass<=0:raise ValueError("Nonpositive incidence mass")
        lines=defaultdict(int)
        for j,t in enumerate(triples):
            if (shape>>j)&1:
                mask=sum(1<<i for i in t)
                for pair in combinations(t,2):lines[pair]|=mask
        sources.append((tuple(sorted(set(lines.values()))),mass))
    return sources

def child_geometry(n,flats,new,memo):
    inc=[[] for i in range(n)]
    for flat in flats:
        for i in range(n):
            if flat>>i&1:inc[i].append(flat)
    colors=[tuple(sorted(m.bit_count() for m in g)) for g in inc]
    # One refinement records multiset of neighboring initial vertex colors
    # along each multiple line. IDs live in a single dictionary for this run.
    pool=memo
    refined=[]
    for i,grp in enumerate(inc):
        adj=tuple(sorted(tuple(sorted(colors[j] for j in range(n) if j!=i and m>>j&1)) for m in grp))
        k=colors[i],adj;refined.append(pool.setdefault(k,len(pool)))
    return tuple(sorted(refined)),refined[new]

def twin_normalizer(n,old):
    # Points on exactly the same multiple lines can be permuted freely
    # inside their block. Normalize the at most two disjoint supports under
    # these permutations before constructing the new incidence hypergraph.
    blocks=defaultdict(list)
    for i in range(n):
        blocks[tuple(a for a in old if a&(1<<i))].append(i)
    tables=[]
    for group in blocks.values():
        pref=[0]
        for i in group:pref.append(pref[-1]|1<<i)
        tables.append((pref[-1],pref))
    def ordered(a,b):
        left=right=0
        for group,prefix in tables:
            u=(a&group).bit_count();v=(b&group).bit_count()
            left|=prefix[u]
            right|=prefix[u+v]^prefix[u]
        return tuple(sorted((left,right)))
    def normalize(bits):
        if len(bits)==2:
            a,b=bits
            return min(ordered(a,b),ordered(b,a))
        a,=bits
        return (sum(pref[(a&g).bit_count()] for g,pref in tables),)
    return normalize

def advance_once(sources,n=10):
    weights=defaultdict(Counter);multiplicity={};memo={};incidences=0
    for old,mass in sources:
        # Removing the new label recovers the source, so no geometry-cache key
        # can recur in a later distinct source incidence class.
        geom={}
        each=Counter()
        normal=twin_normalizer(n,old)
        roles=Counter()
        for bits,count in geometry(n,old,True):
            roles[normal(bits)]+=count
        for bits,count in roles.items():
            update={a for a in bits if a}
            flats=tuple(sorted(set(old)-update|{a|(1<<n) for a in update}))
            if flats not in geom:
                colors,c=child_geometry(n+1,flats,n,memo)
                shape=geometry(n+1,flats)
                H=(colors,*shape)
                geom[flats]=H,c
                if H not in multiplicity:multiplicity[H]=Counter(colors)
            each[geom[flats]]+=count
        for (h,c),count in each.items():weights[h][c]+=mass*count
        incidences+=len(geom)
    return weights,multiplicity,incidences
def counts(weights,multiplicity,n):
    # n is the CURRENT projective parent size, 11 here.
    visible=[0,0,0];relabel=0;allface1=allface2=allface3=0;masssum=Fraction()
    for H,byc in weights.items():
        color,f,e,v,joins,d,h=H
        unif=h==n
        mass=max(a/multiplicity[H][c] for c,a in byc.items())
        if unif:
            if mass>Fraction(458557589,11):raise ValueError("Uniform mass exceeds chamber census")
            mass=Fraction(458557589,11)
        masssum+=mass
        if not unif:
            # Mark each of the n labels; exact lower mass contributes c-color
            # marking types. Also retain observations directly in any color.
            relabel+=sum(max(ceil(mass*k),ceil(byc.get(c,0))) for c,k in multiplicity[H].items())
        s=tuples(f+e,v)
        for i in range(2):visible[i+1]+=ceil(mass*(s[i]-(f**(i+1) if unif else 0)))
        delta=n*joins-d
        mf=mass*Fraction(f,h+1)
        if not unif:allface1+=ceil((n+1)*mf)
        f2,e2,v2=f+2*n-1+delta,e+2*n+2*delta,v+delta
        allface2+=ceil(mf*((e2+v2) if unif else f2+e2+v2))
        if not unif:allface3+=ceil((n+2)*mf*Fraction(f2,h+2))
    visible[0]=relabel
    return dict(mass=str(masssum),raw=visible,lower=[visible[0]+GP[0]+1,visible[1]+GP[1]+1,-(-visible[2]//12)+GP[2]+1],n11RemarkFace=allface1+GP[1]+1,n12TrailingFace=allface2+GP[2]+1,n12RemarkTwoFaces=allface3+GP[2]+1)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    base=Path(__file__).resolve().parent
    parser.add_argument("table",type=Path,nargs="?",default=base/"ten-point-masses.tsv")
    parser.add_argument("--expected",type=Path,help="Check against a receipt from this input")
    parser.add_argument("--output",type=Path)
    a=parser.parse_args()
    sources=initial(a.table)
    weights,k,g=advance_once(sources)
    r=counts(weights,k,11)
    r.update(inputTypes=len(sources),childInvariantBuckets=len(weights),labeledIncidences=g,
             inputSha256=hashlib.sha256(a.table.read_bytes()).hexdigest())
    r["strongestLower"]=[r["lower"][0],max(r["lower"][1],r["n11RemarkFace"]),
                         max(r["lower"][2],r["n12TrailingFace"],r["n12RemarkTwoFaces"])]
    if a.expected and r!=json.loads(a.expected.read_text()):
        raise ValueError("Replay disagrees with expected receipt")
    payload=json.dumps(r,indent=2)
    if a.output:a.output.write_text(payload+"\n")
    print(payload)
if __name__=="__main__":main()
