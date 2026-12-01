import sys,itertools,json,math
from pathlib import Path
w=Path(__file__).parent
import sympy as sp
from sympy.polys.rings import ring
R,t=ring('t',sp.ZZ); V=range(10); lex=list(itertools.combinations(V,3));T=sorted(lex,key=lambda t:t[::-1])
def cross(u,v):return [u[i-2]*v[i-1]-u[i-1]*v[i-2] for i in range(3)]
def prim(vec):
 g=R.zero
 for v in vec:g=g.gcd(v)
 return [v.exquo(g) for v in vec] if g else vec
def solve(hexkey):
 z={tr for j,tr in enumerate(lex) if int(hexkey,16)>>j&1}
 flats=set(frozenset((a,b))|{p for p in V if tuple(sorted((a,b,p))) in z} for a,b in itertools.combinations(V,2))
 flats=[s for s in flats if len(s)>2]
 def grow(frame,seed=None):
  pts=set(frame);steps=[]
  if seed:
   p,line=seed;steps.append((p,[line]));pts.add(p)
  while len(pts)<10:
   opts=[(p,[tuple(sorted(s&pts)[:2]) for s in flats if p in s and len(pts&s)>=2]) for p in V if p not in pts]
   p,lines=max(opts,key=lambda x:len(x[1]))
   if len(lines)<2:return None
   steps.append((p,lines));pts.add(p)
  return steps
 plan=None
 for fr in itertools.combinations(V,4):
  if any(k in z for k in itertools.combinations(fr,3)):continue
  # The seed may be added after any already forced intersections.
  pts=set(fr);pre=[]
  while len(pts)<10:
   opts=[(p,[tuple(sorted(s&pts)[:2]) for s in flats if p in s and len(pts&s)>=2]) for p in V if p not in pts]
   p,lines=max(opts,key=lambda x:len(x[1]))
   if len(lines)<2:break
   pts.add(p);pre.append((p,lines))
  if len(pts)==10:plan=(fr,pre);break
  for p,lines in opts:
   if not lines:continue
   st=grow(pts,(p,lines[0]))
   if st:plan=(fr,pre+st);break
  if plan:break
 if not plan:return {'status':'noPlan'}
 fr,steps=plan;P={}
 for i,v in zip(fr,[(1,0,0),(0,1,0),(0,0,1),(1,1,1)]):P[i]=[R(n) for n in v]
 for p,ls in steps:
  a,b=ls[0]
  if len(ls)==1:P[p]=prim([u+t*v for u,v in zip(P[a],P[b])])
  else:
   c,d=ls[1];P[p]=prim(cross(cross(P[a],P[b]),cross(P[c],P[d])))
 normals={(a,b):cross(P[a],P[b]) for a,b in itertools.combinations(V,2)}
 pol=[sum((u*v for u,v in zip(normals[a,b],P[c])),R.zero) for a,b,c in T]
 if any(not v and tr not in z for tr,v in zip(T,pol)):return {'status':'impossible'}
 g=R.zero
 for tr,v in zip(T,pol):
  if tr in z:g=g.gcd(v)
 if not g:
  x=sp.Symbol('t')
  factors={f.monic() for v in pol if v and v.degree()>0 for f,_ in sp.Poly(v.as_expr(),x).factor_list()[1]}
  product=sp.prod(f.as_expr() for f in factors)
  if factors:
   eps=sp.Rational(1,10)
   while True:
    intervals=[i for i,_ in sp.Poly(product,x).intervals(eps=eps)]
    if all(b[0]>a[1] for a,b in zip(intervals,intervals[1:])):break
    eps/=10
  else:intervals=[]
  samples=([sp.floor(intervals[0][0])-1]+[(a[1]+b[0])/2 for a,b in zip(intervals,intervals[1:])]+[sp.ceiling(intervals[-1][1])+1]) if intervals else [sp.Integer(0)]
  words=[]
  for sample in samples:
   word=''.join('-0+'[int(sp.sign(v.as_expr().subs(x,sample)))+1] for v in pol)
   assert [tr for tr,c in zip(T,word) if c=='0']==[tr for tr in T if tr in z]
   words.append({'word':word,'root':str(sample),'degree':1})
  return {'status':'free','frame':fr,'steps':steps,'separatingFactors':[str(f.as_expr()) for f in sorted(factors,key=str)],'words':words}
 factors=[f for f,_ in g.factor_list()[1] if all(v.rem(f) for tr,v in zip(T,pol) if tr not in z)]
 if not factors:return {'status':'impossible'}
 def coeff(f):return [int(f.get((j,),0)) for j in range(int(f.degree())+1)] if f else []
 out={'status':'root','poly':[coeff(f) for f in factors],'frame':fr,'steps':steps,'points':[[coeff(coord) for coord in P[j]] for j in V],'words':[]}
 for f in factors:
  sym=sp.Poly.from_list(list(reversed(coeff(f))),sp.Symbol('t'));roots=sym.real_roots()
  for root in roots:
   signs=[]
   for tr,v in zip(T,pol):
    q=v.rem(f);expr=sum(n*root**j for j,n in enumerate(coeff(q)));s=sp.sign(expr);assert s in (-1,0,1)
    signs.append('-0+'[int(s)+1])
   out['words'].append({'root':str(root),'word':''.join(signs),'degree':int(f.degree())})
 return out
if __name__=='__main__':
 keys=Path(sys.argv[1] if len(sys.argv)>1 else w.parent/'inputs/shape-hex.txt').read_text().splitlines()
 with (w/'results.jsonl').open('w') as dst:
  for key in keys:
   r=solve(key);r['shape']=key;dst.write(json.dumps(r)+'\n');dst.flush()
   if any(x['degree']>1 for x in r.get('words',[])):print(key,r['poly'],flush=True)
