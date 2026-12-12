"""Write closed Lean proofs for all disjointness and coverage tests."""
from generate import *

sections = []

def write(name,imports,body):
    sections.append('/-! ## '+name+' -/\n\n'+'\n'.join(body))
from fractions import Fraction


def pairs():
    for i,j in combinations(range(25),2):
        d = [x-y for x,y in zip(LABEL[i],LABEL[j])]
        if max(map(abs,d))>1: continue
        a = d.index(1)
        if i < 15 <= j:
            if min(d)==0:
                kind='edge'
                b,c = [t for t in AX if t!=a]
                ordinary=('edge',slot(i,a),slot(j,a))
                branches=[('cut',slot(i,a),slot(j,a),slot(i,t),slot(j,t)) for t in (b,c)]
            else:
                kind='vertex'
                c=d.index(-1)
                b=3-a-c
                ordinary=('turn',slot(i,c),slot(j,c))
                branches=[]
        else:
            b=d.index(-1)
            c=3-a-b
            x,y,z,t=slot(i,a),slot(j,a),slot(i,b),slot(j,b)
            if i<15:
                kind='upright'
                ordinary=('turn',z,y)
                branches=[('dom',x,y),('dom',t,z)]
            else:
                kind='inverted'
                ordinary=('turn',x,t)
                branches=[('dom',y,x),('dom',z,t)]
        yield (i,j), (kind,a,b,c), ordinary, branches

def good(r):
    return 'Good m.x ('+fmt(r)+') true'

def licenses():
    out=[]
    registry={}
    for (i,j),(kind,a,b,c),o,bs in pairs():
        name=f'p{i}_{j}'
        ty=good(o)
        if bs: ty+=' ∧ ('+good(bs[0])+' ∨ '+good(bs[1])+')'
        for r in [o]+bs:
            assert r not in registry
            registry[r]=i,j,name,o,bs
        out.append(f'theorem {name} (m : Model) (li : {i} ∉ m.absent) (lj : {j} ∉ m.absent) :\n'
                  f'    {ty} :=\n  m.{kind}Pair {i} {j} {a} {b} {c}\n   '
                  + ' (by decide)'*9+' li lj\n')
    return out,registry

def copies(s):
    return {mask(p[i] for i in bits(s)): k for k,p in reversed(list(enumerate(PERMS)))}

def selection():
    ts=trees()
    holes=[mask(h) for h,t in ts]
    orbits=[copies(support(t)) for _,t in ts]
    cover=[{j for j,h in enumerate(holes) if any(s&h==0 for s in orb)} for orb in orbits]
    costs=[len(set(leaves(t))) for _,t in ts]
    uncovered=set(range(len(ts)))
    chosen=[]
    while uncovered:
        i=max(range(len(ts)),key=lambda i:Fraction(len(cover[i]&uncovered),costs[i]))
        assert cover[i]&uncovered
        uncovered-=cover[i]
        chosen.append(i)
    for i in chosen[::-1]:
        if len(set().union(*(cover[k] for k in chosen if k!=i)))==len(ts):
            chosen.remove(i)
    loops=[tuple((tuple(r),n) for r,n in l) for l in json.loads((HERE/'loops.json').read_bytes())]
    roots={}
    for t in sorted(loops,key=lambda t:(support(t).bit_count(),len(t),support(t))):
        s=support(t)
        if not any(w & s == w for r in roots for w in copies(r)): roots[s]=t
    print('Loop representatives',len(roots),'Tree representatives',len(chosen),sorted(chosen))
    for k in sorted(chosen):
        s=support(ts[k][1])
        assert all(s & t != t for r in roots for t in copies(r))
        roots[s]=ts[k][1]
    return roots

def cover(roots):
    family={u:(s,j) for s in roots for u,j in copies(s).items()}
    options=sorted(family,key=lambda s:(s.bit_count(),s))
    current={0}
    steps={}
    for d in range(6):
        more=set()
        for p in sorted(current):
            t=next(t for t in options if not t & p)
            steps[p]=t
            if d<5:more.update(p | (1<<j) for j in bits(t))
        current=more
    used={s:family[s] for s in sorted(set(steps.values()))}
    print('Used supports',len(used),'coverage',Counter(p.bit_count() for p in steps))
    return steps,used

preamble="""theorem hitRule (m : Model) (s : ℕ)
    (f : (∀ i : ℕ, i < 25 → s.testBit i = true → i ∉ m.absent) → False) :
    Hit m.absent s := by
  by_contra hn
  exact f (fun i hi hs ha => hn ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_range.mpr hi, hs⟩, ha⟩)
"""

def contradiction(s,t,registry,index):
    lines=[f'theorem b{s} (m : Model) : Hit m.absent {s} :=',
           f'  hitRule m {s} fun live =>']
    for i in bits(s):
        lines.append(f'  have l{i} := live {i} (by decide) rfl')
    names=set()
    hyps={}
    for r in sorted(set(terms(t))):
        i,j,name,ordinary,branches=registry[r]
        if name not in names:
            lines.append(f'  have h{name} := {name} m l{i} l{j}')
            names.add(name)
        if r==ordinary: hyps[r]='h'+name+('.1' if branches else '')
    def go(t,env,d):
        if not isinstance(t,dict):
            return f'd{index[t]} m '+' '.join(env[r] for r,w in t)
        i,j,name,o,bs=registry[next(iter(t))]
        assert set(t)==set(bs)
        x=f'z{d}'
        return f'Or.elim h{name}.2'+''.join(f'\n{" "*(4+2*d)}(fun {x} => '+go(t[b],{**env,b:x},d+1)+')' for b in bs)
    lines.append('  '+go(t,hyps,0)+'\n')
    return '\n'.join(lines)

def support_lemma(t,s,r):
    return (f'theorem a{t} : ∀ m : Model, Hit m.absent {t} :=\n  '+
            (f'b{s}' if s==t else f'permute_hit {r} b{s} (by unfold Carries; decide +kernel)')+'\n')

def case(p,s):
    prefix=f'theorem omit{p} (m : Model) (h : m.absent.card = 5) : Impossible m.absent {p} :=\n  '
    if p.bit_count()==5:
        return prefix+f'leafFast h rfl rfl (a{s} m)\n'
    refs=', '.join(f'omit{p | 1<<j} m h' for j in bits(s))
    return prefix+f'nodeFast {bits(s)} rfl (a{s} m) ⟨{refs}, True.intro⟩\n'

conclusion="""theorem noTwenty (m : Model) (h : m.absent.card = 5) : False :=
  root (omit0 m h)

theorem lower_twenty :
    LeapsInBounds.CircleInTriangle.RadicalLowerBound 20 [(10,1),(2,3)] 1 :=
  bound_of_absences noTwenty

#print axioms T20.lower_twenty
"""

def generate():
    roots=selection()
    steps,used=cover(roots)
    kept={s:t for s,t in roots.items() if s in {x for x,_ in used.values()}}
    ls=sorted({l for t in kept.values() for l in leaves(t)})
    index={l:i for i,l in enumerate(ls)}
    req=sorted({r for leaf in ls for r,_ in expand(leaf)[0]})
    print('Proofs',len(kept),'distinct leaves',len(ls),'occurrences',sum(len(list(leaves(t))) for t in kept.values()))
    lic,reg=licenses()
    write('License',['Interface'],lic+[preamble])
    write('Dual',['Atoms','Masses'],[acc]+[weak_def(r) for r in req]+[dual(i,l) for i,l in enumerate(ls)])
    write('Exclusions',['Dual','License','Symmetry'],
          [contradiction(s,t,reg,index) for s,t in kept.items()]+[support_lemma(t,*pair) for t,pair in used.items()])
    write('Complete',['CompactCover','Conclude','Exclusions'],
          [case(p,s) for p,s in reversed(list(steps.items()))]+[conclusion])


if __name__=='__main__':
    generate()
    header='''import LeapsInBounds.Proofs.Triangle20

/-!
# The exact lower bound for twenty unit disks in an equilateral triangle

Generated by assemble.py. Every arithmetic identity, branching step
and coverage claim below is independently checked by the Lean kernel.
Prepared by OpenAI Codex.
-/

namespace T20

set_option maxRecDepth 4096
set_option maxHeartbeats 1500000

'''
    text=header+'\n'.join(sections)+'\nend T20\n'
    (HERE/'Triangle20Proof.lean').write_bytes(text.encode('utf-8'))
