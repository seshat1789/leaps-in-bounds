import json
from special import build,Z,key
import solve as s
fr,steps,P,pol=build();x,y=s.sp.symbols('x y')
expr=[q.as_expr() for q in pol]
eq=[s.sp.factor(e) for tr,e in zip(s.T,expr) if tr in Z and e!=0]
assert any(s.sp.factor(e) in (x,-x) for tr,e in zip(s.T,expr) if tr not in Z)
assert any(s.sp.factor(e) in (x+1,-x-1) for tr,e in zip(s.T,expr) if tr not in Z)
assert any(s.sp.cancel(e/((x+1)*(2*x*y+1))) in (1,-1) for e in eq)
subs={y:-1/(2*x)}
num=[s.sp.fraction(s.sp.cancel(e.subs(subs)))[0] for e in eq]
g=s.sp.Poly(s.sp.gcd_list(num),x)
sol=[]
for a in g.real_roots():
 if a==0 or a==-1:continue
 vs=[s.sp.sign(s.sp.simplify(e.subs(subs).subs(x,a))) for e in expr];assert all(k in (-1,0,1) for k in vs)
 if any((v==0)!=(tr in Z) for v,tr in zip(vs,s.T)):continue
 sol.append({'word':''.join('-0+'[int(v)+1] for v in vs),'root':str(a),'degree':s.sp.degree(s.sp.minpoly(a))})
r={'shape':key,'status':'twoParameter','frame':fr,'steps':steps,'equations':list(map(str,eq)),'eliminant':str(g.as_expr()),'points':[[str(f) for f in P[i]] for i in s.V],'words':sol}
(s.w/'special-result.json').write_text(json.dumps(r,default=int,indent=2));print(r['eliminant'],[(q['root'],q['degree']) for q in sol])
