"""Produce the interval subproofs for the eight quadrant orientations.

Only the generated Lean proofs are evidence. The generator is deliberately
outside the proof path. All rounding below is outward using integer isqrt.
"""
from pathlib import Path
from math import isqrt
from dataclasses import dataclass
import json

root = Path(__file__).resolve().parent
proof = root/'cases'
tt = ['false','true']
R = 20000
HALF = 18661
S = 37321
T = isqrt(R*R - HALF*HALF)
assert T == 7194
core = [(2,0),(3,1),(0,2),(1,3),(2,2),None,(0,0)]
targets = [(-100,100),(9900,10100),(19900,20100),(37221,37420)]
bounds = ['boundZero','boundOne','boundTwo','boundL']

@dataclass
class Entry:
    name:str
    value:int

def style(i):
    return tt[i//2]

def iscore(q):
    for i,pt in enumerate(core):
        if not pt:
            continue
        for j,t in enumerate(pt):
            if q[i][2*j].value < targets[t][0] or q[i][2*j+1].value > targets[t][1]:
                return False
    return True

def textterm(rule,args,check=True):
    return rule+' '+' '.join(str(x) for x in args)+(' (by decide)' if check else '')

def inp(orient):
    rows = []
    lines = []
    def add(name,value,term):
        lines.append(('have '+name+' := '+term,name))
        return Entry(name,value)
    for i in range(7):
        row=[]
        p = add('p'+str(i),0,f'initial (p := p) (i := {i}) h.p{i}')
        for j,v in enumerate([i in (0,1,4,5),i in (2,3,4,5)]):
            for b in (0,1):
                row.append(Entry(p.name+'.'+str(j+1)+'.'+str(b+1),
                        (18660 if v else 0) if b==0 else (37321 if v else 18661)))
        rows.append(row)
    for f in range(3):
        a,b = 2*f,2*f+1
        for d in (0,2):
            r,l = (b,a) if not d or not ((orient>>f)&1) else (a,b)
            k=2-d
            cond=f'hy{f}' if d else f'(show axis p {a} false ≤ axis p {b} false from mul_le_mul_of_nonneg_right h.x{a}{b} (by norm_num : (0:ℝ) ≤ 10000))'
            refs = [rows[r][k+1],rows[l][k],rows[l][k+1],rows[r][k]]
            g=add(f's{a}{d}',T,textterm('startGap',['h',r,l,style(d),cond]+[e.name for e in refs]))
            A,B=rows[r][d+1],rows[l][d]
            rows[r][d]=add(f'lo{r}{d}',B.value+T,'gapLo '+g.name+' '+B.name)
            rows[l][d+1]=add(f'hi{l}{d}',A.value-T,'gapHi '+g.name+' '+A.name)
    return rows,lines

def produce(orient,iters=24):
    uid = 0
    visits = 0
    def fresh(prefix):
        nonlocal uid
        uid+=1
        return prefix+str(uid)
    def clean(lines,suffix):
        import re
        def used(t):
            return set(re.findall(r'\b[A-Za-z][A-Za-z0-9]*\b',t))
        names=used('\n'.join(suffix))
        kept=[]
        for line,key in lines[::-1]:
            if key in names:
                kept.append(line)
                names.update(used(line))
        return kept[::-1]+suffix
    def solve(q,depth):
        nonlocal visits
        assert depth<35
        visits+=1
        lines=[]
        def add(term,prefix='g'):
            var=fresh(prefix)
            lines.append(('have '+var+' := '+term,var))
            return var
        def done(suffix):
            return clean(lines,suffix)
        def local():
            suffix=['apply core_impossible h','exact ⟨']
            for i,pt in enumerate(core):
                if not pt:continue
                args=[e.name for e in q[i]]+['('+bounds[t]+' (by decide))' for t in pt]
                suffix.append('  '+textterm('closePoint',args,False)+(',' if i!=6 else '⟩'))
            return done(suffix)
        for sweep in range(iters):
            change=False
            for i in range(7):
                for j in range(i):
                    for axis in (0,2):
                        k=2-axis
                        def gap(a,b,d):
                            return q[a][d+1].value-q[b][d].value
                        opposite=max(gap(i,j,k),gap(j,i,k))
                        if opposite>R:continue
                        r=isqrt(R*R-opposite*opposite)
                        a,b=(j,i) if gap(i,j,axis)<=r else (i,j)
                        if gap(b,a,axis)>r:continue
                        lo=q[b][axis]
                        hi=q[a][axis+1]
                        x=lo.value+r
                        y=hi.value-r
                        if x<=q[a][axis].value and y>=q[b][axis+1].value and gap(a,b,axis)>r:
                            continue
                        before=[q[a][axis],q[b][axis+1],q[a][k+1],q[b][k],q[b][k+1],q[a][k]]
                        g=add(textterm('gap_step',['h',a,b,style(axis),r]+[t.name for t in before]))
                        if gap(a,b,axis)<=r:
                            return done([textterm('exact clash',[g,hi.name,lo.name])])
                        if x>q[a][axis].value:
                            q[a][axis]=Entry(add(f'gapLo {g} {lo.name}','l'),x)
                        if y<q[b][axis+1].value:
                            q[b][axis+1]=Entry(add(f'gapHi {g} {hi.name}','u'),y)
                        change=True
                        if iscore(q):return local()
            if not change:break
        wt,i,k=max((q[i][k+1].value-q[i][k].value,-i,-k)
                 for i in range(7) if i!=5 or q[4][1].value>25000 for k in (0,2))
        i,k=-i,-k
        assert wt>1,(orient,depth)
        m=(q[i][k+1].value+q[i][k].value)//2
        kids=[]
        for side in (1,0):
            child=[a[:] for a in q]
            var=fresh('cut')
            child[i][k+side]=Entry(var,m)
            body=solve(child,depth+1)
            if var not in ('\n'.join(body)):
                return done(body)
            kids+=['· intro '+var]+['  '+s for s in body]
        return done([f'refine branch p {i} {style(k)} {m} ?_ ?_']+kids)
    q,start=inp(orient)
    body=clean(start,solve(q,0))
    title=['module','','public import LeapsInBounds.Proofs.C7.Base','public import LeapsInBounds.Proofs.C7.Local','',
           'namespace LeapsInBounds.Proofs.C7','',
           '/-- The three comparisons specify the vertical orders of the pairs',
           'in the bottom-right, top-left and top-right quadrants. -/',
           'public theorem case'+str(orient)+' {p : Fin 7 → Point} (h : Pattern p)']
    for f in range(3):
        a,b=2*f,2*f+1
        if (orient>>f)&1:a,b=b,a
        title.append(f'    (hy{f} : axis p {a} true ≤ axis p {b} true)')
    title[-1]+=' : False := by'
    if orient == 0:
        title[7:7] = ['set_option maxHeartbeats 1500000 in','set_option maxRecDepth 2048 in']
    content='\n'.join(title+['  '+s for s in body]+['','end LeapsInBounds.Proofs.C7',''])
    return content,(visits,content.count('refine branch'),content.count('gap_step'),len(content.encode()))

if __name__=='__main__':
    proof.mkdir()
    receipt={}
    for o in range(8):
        choices=[produce(o,n) for n in ((4,6,9,12,16,24) if o in (0,7) else (24,))]
        body,stats=min(choices,key=lambda p:p[1][-1])
        print(o,stats)
        receipt[o]=stats
        (proof/f'Case{o}.lean').write_bytes(body.encode())
    (root/'generated.json').write_text(json.dumps(receipt,indent=2))
