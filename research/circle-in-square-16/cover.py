"""Write the short finite cover check and its transformed patterns."""
from generate import inventory,patterns,lean,module,proof,ids
from itertools import combinations

def reduce_images(images):
    # Remove any image redundant for the final 4,845-way cover.
    missing = [sum(1<<j for j in c) for c in combinations(range(20),4)]
    contains = []
    counts = [0]*len(missing)
    for ls,*_ in images:
        m = sum(1<<j for j in ls)
        seen = [j for j,e in enumerate(missing) if not m&e]
        contains.append(seen)
        for k in seen:counts[k]+=1
    assert min(counts)>0
    keep = []
    for i in sorted(range(len(images)),key=lambda i:(images[i][1],not any(images[i][2:])),reverse=False):
        if all(counts[j]>1 for j in contains[i]) and any(images[i][2:]):
            for k in contains[i]:counts[k]-=1
        else:keep.append(i)
    assert min(counts)>0
    print(len(keep),'images retained')
    return [images[i] for i in sorted(keep)]

intro="""private theorem prepend {a : List ℕ} {l : List (List ℕ)} (h : Banned a)
    (hs : ∀ r ∈ l, Banned r) : ∀ r ∈ a :: l, Banned r := by
  intro r hr
  rcases List.mem_cons.mp hr with rfl | hr
  · exact h
  · exact hs r hr

private theorem combine {a b : List (List ℕ)} (ha : ∀ r ∈ a, Banned r)
    (hb : ∀ r ∈ b, Banned r) : ∀ r ∈ a ++ b, Banned r := by
  intro r hr
  exact (List.mem_append.mp hr).elim (ha r) (hb r)

private theorem transported (xs ys : List ℕ) (fx fy : Bool) (k : ℤ)
    (h : Banned xs) (hc : MoveOK xs fx fy k)
    (he : xs.map (move fx fy k) = ys) : Banned ys := by
  rw [← he]
  exact move_banned xs fx fy k h hc
"""

def write():
    images = reduce_images(list(inventory()))
    # Allow the kernel to check the masks once, before traversing the tree.
    masks = [(i,sum(1<<j for j,(ls,*_) in enumerate(images) if i not in ls)) for i in range(20)]
    rows = []
    facts = []
    lines = [intro]
    for j in range(0,len(images),12):
        block = images[j:j+12]
        name = 'batch'+str(j//12)
        fact = 'ban'+str(j//12)
        rows.append(name)
        facts.append(fact)
        lines.append('private def '+name+' : List (List ℕ) :=\n  ['+',\n   '.join(lean(ls) for ls,*_ in block)+']\n')
        lines.extend(['set_option maxHeartbeats 1500000 in',f'private theorem {fact} : ∀ r ∈ {name}, Banned r := by','  unfold '+name])
        for ls,i,fx,fy,k in block:
            lines.append('  refine prepend ?_ ?_')
            if not fx and not fy and not k:
                lines.append('  · exact pattern'+str(i))
            else:
                lines.append('  · exact transported '+lean(ids(patterns[i]))+' _ '+str(fx).lower()+' '+str(fy).lower()+' ('+str(k)+')')
                lines.append('      pattern'+str(i)+' (by decide) (by decide)')
        lines.append('  simp\n')
    lines+=['private def obstructions : List (List ℕ) :=','  '+' ++ '.join(rows),'',
            'private theorem banned : ∀ r ∈ obstructions, Banned r := by',
            '  unfold obstructions','  exact '+'(combine '*(len(facts)-1)+facts[0]+''.join(' '+f+')' for f in facts[1:]),'',
            'set_option maxRecDepth 4096 in','private theorem bounds : ∀ r ∈ obstructions, ∀ i ∈ r, i < 20 := by',
            '  decide +kernel','',
            'private def masks : List (ℕ × ℕ) :=',
            '  ['+',\n   '.join(f'({i},{m})' for i,m in masks)+']','',
            'set_option maxRecDepth 4096 in',
            'private theorem computed :',
            '    (List.range 20).map (fun i => (i, avoidMask i obstructions)) = masks := by',
            '  decide +kernel','',
            '/-- Choose the four empty cells in all possible ways. In each case',
            'a forbidden pattern remains entirely within the occupied cells. -/',
            'set_option maxRecDepth 4096 in',
            'private theorem exhaustive : covers obstructions = true := by',
            '  unfold covers','  rw [computed]','  decide +kernel','',
            'public theorem no_cells (s : Finset ℕ) (p : ℕ → Point) (hs : s ⊆ Finset.range 20)',
            '    (hc : s.card = 16) (hv : Valid p s) : False :=',
            '  cover_impossible obstructions banned bounds exhaustive s p hs hc hv']
    block = '\n'.join(lines).replace('/-- Choose','/- Choose')
    module('Cover',['Counting','Motion']+sorted(p.stem for p in proof.glob('Case*.lean')),block)

if __name__=='__main__':write()
