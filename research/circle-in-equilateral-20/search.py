"""Optional search for the twenty-disk certificate. See README.md."""
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
import gzip
import json
import warnings
import numpy as np
from scipy.optimize import linprog
from fractions import Fraction
from math import lcm

warnings.filterwarnings("ignore",message="Unrecognized options detected")

def triples(n):
    for i in range(n+1):
        for j in range(n-i+1):
            yield i,j,n-i-j

def cells(k):
    return [*triples(k-1),*triples(k-2)]

def comparisons(k):
    ps=cells(k)
    lower={}
    upper=set()
    for i,p in enumerate(ps):
        for a,b in combinations(range(3),2):upper.add((3*i+a,3*i+b))
        for j,q in enumerate(ps[i+1:],i+1):
            d=[x-y for x,y in zip(p,q)]
            if max(map(abs,d))>1:continue
            if sum(d)==1 and min(d)==0:
                a=d.index(1)
                lower[3*i+a]=3*j+a
                lower[3*j+a]=3*i+a
            elif sum(d)==0:
                # For ups, u_{smaller side}+v_{smaller side} < 1.
                a=1 if sum(p)==k-1 else -1
                upper.add((3*i+d.index(-a),3*j+d.index(a)))
            elif sum(d)==1 and min(d)==-1:
                a=d.index(-1)
                upper.add((3*i+a,3*j+a))
            else:raise AssertionError((p,q,d))
    return lower,upper

def graph(k):
    l,u=comparisons(k)
    g={i:set() for i in l}
    for i,j in u:
        if i not in l or j not in l:continue
        g[l[i]].add(j)
        g[l[j]].add(i)
    return g,l

def cycle(g,l,exclude):
    alive={i for i in l if i//3 not in exclude and l[i]//3 not in exclude}
    def dfs(v,path):
        if v in path:return path[path.index(v):]
        if v not in alive:return
        alive.remove(v)
        for t in g[v]:
            res=dfs(t,path+[v])
            if res:return res
    while alive:
        found=dfs(min(alive),[])
        if found:return found

def hard_sets():
    labels=cells(5)
    g,l=graph(5)
    seen=set()
    for holes in combinations(range(25),5):
        if cycle(g,l,holes):continue
        rep=min(tuple(sorted(tuple(labels[i][j] for j in perm) for i in holes))
                for perm in permutations(range(3)))
        seen.add(tuple(labels.index(t) for t in rep))
    return sorted(seen)

class Solver:
    def __init__(self, h, k=5, m=4):
        pts=cells(k)
        self.h=h
        self.k=k
        self.m=m
        self.live=[i for i in range(len(pts)) if i not in h]
        self.loc={i:i0 for i0,i in enumerate(self.live)}
        self.n=len(self.live)
        self.pts=pts
        self.nd=3*self.n
        self.cnt=Counter()
        self.c=np.zeros(self.nd+1);self.c[-1]=-1
        self.eq=np.zeros((self.n,self.nd+1))
        for i in range(self.n):self.eq[i,3*i:3*i+3]=1
        self.rhs=np.ones(self.n)
        self.frames=[]
        self.store={}
        self.base=[]
        self.clauses=[]
        self.clues=[]
        self.duals=[]
        self.conflicts=[]
        self.bound=10000
        def row(const,entries,desc):
            f=np.zeros(self.nd+1,dtype=np.int64)
            for i,d,v in entries:f[self.loc[i]*3+d]+=v
            f[-1]=const
            key=f.tobytes()
            if key not in self.store:
                self.store[key]=len(self.frames)
                self.frames.append(f)
                self.clues.append(desc)
            return self.store[key]
        def aff(i,j,k,w=1):
            a=1 if sum(pts[i])==self.k-1 else -1
            b=1 if sum(pts[j])==self.k-1 else -1
            z=w*(pts[i][k]+int(a<0)-pts[j][k]-int(b<0)-1)
            return z,[(i,k,w*a),(j,k,-w*b)]
        lo,up=comparisons(k)
        for a,b in sorted(up):
            i,u=divmod(a,3)
            j,v=divmod(b,3)
            if i==j or i in h or j in h:continue
            self.base.append(row(1,[(i,u,-1),(j,v,-1)],('turn',i,j,u,v)))
        for i,j in combinations(self.live,2):
            if max(abs(x-y) for x,y in zip(pts[i],pts[j]))>1:continue
            opts=[]
            fine=[]
            for a,b in [(i,j),(j,i)]:
                for t in range(3):
                    if pts[a][t]<=pts[b][t]:continue
                    const,ent=aff(a,b,t)
                    opts.append(row(const,ent,('axis',a,b,t)))
                    for s in range(3):
                        if s==t:continue
                        c,e=aff(a,b,s)
                        fine.append(row(m*const+c+1,[(x,y,m*z) for x,y,z in ent]+e,('cut',a,b,t,s)))
            if len(opts)==1:self.base+=opts
            else:self.clauses.append(opts)
            if m:self.clauses.append(fine)
        self.F=np.array(self.frames,dtype=np.int64)
        self.A=-self.F.astype(float)
        self.A[:,-1]=1
        self.b=self.F[:,-1].astype(float)
        self.bounds=[(0,None)]*self.nd+[(None,None)]

    def checkdual(self,active,res):
        w=[(i,Fraction(float(-t)).limit_denominator(10000000)) for i,t in zip(active,res.ineqlin.marginals) if t< -1e-10]
        d=lcm(*(q.denominator for _,q in w))
        ints=[(i,int(q*d)) for i,q in w]
        v=[sum(int(self.F[i,k])*a for i,a in ints) for k in range(self.nd+1)]
        assert ints and all(a>0 for _,a in ints)
        assert v[-1]+sum(max(v[j:j+3]) for j in range(0,self.nd,3))<=0,(res.fun,w,d)
        return ints

    def solve(self,mode=0):
        self.cnt.clear()
        self.duals=[]
        self.conflicts=[]
        def rec(branch,cs):
            self.cnt['visits']+=1
            if self.cnt['visits']>self.bound:raise TimeoutError
            self.cnt['depth']=max(self.cnt['depth'],len(branch))
            chosen=set(branch)
            for ix,conf in enumerate(self.conflicts):
                if conf<=chosen:
                    self.cnt['cached']+=1
                    return ix
            self.cnt['calls']+=1
            active=self.base+branch
            res=linprog(self.c,A_ub=self.A[active],b_ub=self.b[active],A_eq=self.eq,b_eq=self.rhs,bounds=self.bounds,options={'threads':1})
            assert res.success,res
            if -res.fun<=1e-8:
                proof=self.checkdual(active,res)
                needed={i for i,w in proof if i in chosen}
                self.conflicts.append(needed)
                self.duals.append(proof)
                return len(self.duals)-1
            values=self.F[:,:-1]@res.x[:-1]+self.F[:,-1]
            bad=[]
            for idx in cs:
                clause=self.clauses[idx]
                top=max(values[i] for i in clause)
                if top<=1e-8:
                    scale=self.m if self.clues[clause[0]][0]=='cut' else 1
                    key=(len(clause),top/scale,idx) if mode==0 else (top/scale,len(clause),idx)
                    bad.append((key,idx))
            if not bad:
                self.witness=res.x
                raise ValueError('feasible')
            idx=min(bad)[1]
            nxt=[i for i in cs if i!=idx]
            nodes=[]
            for v in self.clauses[idx]:
                node=rec(branch+[v],nxt)
                if isinstance(node,int) and v not in self.conflicts[node]:return node
                nodes.append(node)
            return [idx,*nodes]
        return rec([],list(range(len(self.clauses))))

def flatten(s,node):
    if type(node)==int:
        return [[*s.clues[i],w] for i,w in s.duals[node]]
    return {'split':[s.clues[j] for j in s.clauses[node[0]]],'cases':[flatten(s,x) for x in node[1:]]}

def main():
    out=[]
    for h in hard_sets():
        solver=Solver(h)
        solver.bound=20000
        out.append((h,flatten(solver,solver.solve())))
    result=json.dumps(out,separators=(',',':')).encode('ascii')
    path=Path(__file__).with_name('regenerated.json.gz')
    path.write_bytes(gzip.compress(result,compresslevel=9,mtime=0))
    print(len(out),'proof trees written to',path)

if __name__=='__main__':
    main()
