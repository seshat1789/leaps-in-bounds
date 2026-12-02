"""Linear realization and exact dual tests for signed configurations covered by three lines."""
import itertools,json,sys
from classify import *
from collections import Counter
from pathlib import Path
w=Path(sys.argv[1])
def realize(word):
 chi=lambda i,j,k:ch(word,(i,j,k))
 lines={q:set(q) for q in itertools.combinations(range(10),2)}
 for t,s in zip(T,word):
  if s=='0':
   for ij in itertools.combinations(t,2):lines[ij].update(t)
 flats=sorted({tuple(sorted(x)) for x in lines.values() if len(x)==4})
 A,B=next((set(a),set(b)) for a,b in itertools.combinations(flats,2) if not set(a)&set(b))
 u,v=sorted(set(range(10))-A-B);groups=[A,B,lines[u,v]]
 line=[sorted(g)[:2] for g in groups]
 H=[[0 if p in g else chi(*ab,p) for g,ab in zip(groups,line)] for p in range(10)]
 P=[]
 for i,h in enumerate(H):
    col=[];single=True
    for s in h:
     if s==0:col.append(None)
     elif single:col.append((s,-1));single=False
     else:col.append((s,i))
    P.append(col)
 def ge(rows,bounds,row,s):
    if not any(row):return s==0
    if s:rows.append([s*t for t in row]);bounds.append(1)
    else:rows.extend([row,[-t for t in row]]);bounds.extend([0,0])
    return True
 def vert(V):
    V=normalize(V)
    assert all(sign(det(*(V[i] for i in tr)))==chi(*tr) for tr in T)
    return V
 fail=[]
 for delta in [1,-1]:
    rows=[];bounds=[]
    for tr in T:
     terms=[]
     for pi in itertools.permutations(range(3)):
      vs=[P[i][j] for i,j in zip(tr,pi)]
      if None in vs:continue
      s=parity(pi)*math.prod(t for t,j in vs);row=[0]*10
      for t,j in vs:
       if j>=0:row[j]+=1
      terms.append((s,row))
     desired=delta*chi(*tr)
     if not terms:
      if desired:break
     elif all(s==terms[0][0] for s,row in terms):
      if desired!=terms[0][0]:break
     else:
      assert len(terms)==2
      (a1,v1),(_,v2)=terms
      if not ge(rows,bounds,[a1*(r-s) for r,s in zip(v1,v2)],desired):break
    else:
     ex,cert=lp(rows,bounds)
     if ex is not None:
      V=[[Fraction(0) if z is None else delta*z[0]*Fraction(2)**(ex[z[1]] if z[1]>=0 else 0) for z in col] for col in P]
      return 'triangle',vert([[int(v*math.lcm(*(t.denominator for t in p))) for v in p] for p in V])
     fail.append(cert);continue
    fail.append(['sign',tr])
 if all(sum(i in g for g in groups)==1 for i in range(10)):
    X=[next(j for j,g in enumerate(groups) if i in g) for i in range(10)]
    for S in itertools.product((1,-1),repeat=3):
     zz=[{S[j]*H[i][j]*sign(X[i]-j) for j in range(3) if j!=X[i]} for i in range(10)]
     if any(len(z)!=1 for z in zz):continue
     gauge=[z.pop() for z in zz];rows=[];bounds=[]
     for i,j,k in T:
      row=[0]*10;row[i]=X[k]-X[j];row[j]=X[i]-X[k];row[k]=X[j]-X[i]
      if not ge(rows,bounds,row,chi(i,j,k)*gauge[i]*gauge[j]*gauge[k]):break
     else:
      ex,cert=lp(rows,bounds)
      if ex is not None:return 'parallel',vert([[gauge[i]*X[i],gauge[i]*ex[i],gauge[i]] for i in range(10)])
      fail.append(cert);continue
     fail.append(['sign',(i,j,k)])
 return 'nonreal',fail
if __name__=='__main__':
 count=Counter()
 with (w/'fields.jsonl').open('w',buffering=1) as out:
    for s in (w/'classes.jsonl').open():
        r=json.loads(s);kind,res=realize(r['word']);count[kind]+=1
        print(json.dumps(dict(key=r['key'],kind=kind,evidence=res),separators=(',',':')),file=out)
 print(count)
