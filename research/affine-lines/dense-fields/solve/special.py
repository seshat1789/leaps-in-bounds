import solve as s,itertools
from sympy.polys.rings import ring
R,x,y=ring('x,y',s.sp.ZZ)
key='000000610221004802000808400000';Z={t for j,t in enumerate(s.lex) if int(key,16)>>j&1}
def plans():
 for frame in itertools.combinations(s.V,4):
  if any(t in Z for t in itertools.combinations(frame,3)):continue
  def rec(pts,used,steps):
   if len(pts)==10:
    yield frame,steps
    return
   choices=[]
   for p in set(s.V)-pts:
    ls=[tuple(sorted(set(t)-{p})) for t in sorted(Z) if p in t and set(t)-{p}<=pts]
    if ls:choices.append((p,ls))
   if not choices:return
   best=max(len(ls) for p,ls in choices)
   for p,ls in choices:
    if len(ls)!=best:continue
    cost=int(best==1)
    if used+cost<=2:yield from rec(pts|{p},used+cost,steps+[(p,ls)])
    if best>=2:break
  yield from rec(set(frame),0,[])
def prim(vec):
 g=R.zero
 for v in vec:g=g.gcd(v)
 return [v.exquo(g) for v in vec] if g else vec
def build():
 fr,steps=next(plans());P={}
 for j,pt in zip(fr,[(1,0,0),(0,1,0),(0,0,1),(1,1,1)]):P[j]=[R(n) for n in pt]
 gen=iter((x,y))
 for p,ls in steps:
  a,b=ls[0]
  if len(ls)==1:
   u=next(gen);P[p]=prim([v+u*z for v,z in zip(P[a],P[b])])
  else:
   c,d=ls[1];P[p]=prim(s.cross(s.cross(P[a],P[b]),s.cross(P[c],P[d])))
 pol=[sum((u*v for u,v in zip(s.cross(P[a],P[b]),P[c])),R.zero) for a,b,c in s.T]
 return fr,steps,P,pol
if __name__=='__main__':
 fr,st,P,pol=build()
 print(fr,st)
 print([q.factor_list() for t,q in zip(s.T,pol) if t in Z and q]);print([str(q) for q in set(pol) if q and q.degree()>0][:24])
