"""Verify the supporting constraints at the deepest mixed-code direction."""
from itertools import combinations, product


def peak_rows(rows):
    signs = (1,-1,-1)
    zeros = (0,)*11
    triples = [set() for _ in range(3)]
    for p,q in rows:
        if q != zeros or any(v not in (0,6) for v in p[:8]):
            continue
        indices = tuple(i for i in range(8) if p[i])
        if len(indices) != 3:
            continue
        for j in range(3):
            if p[8:] == tuple(6*signs[k] if j==k else 0 for k in range(3)):
                triples[j].add(indices)
    assert all(len(layer)==8 for layer in triples)
    assert all(sum(i in triple for triple in layer)==3 for i in range(8) for layer in triples)
    pairs = {tuple(j for j in range(8) if p[j]) for p,q in rows if any(q) and any(p)}
    assert len(pairs)==4 and sorted(i for pair in pairs for i in pair)==list(range(8))
    for i,j in combinations(range(8),2):
        hits = sum(i in t and j in t for layer in triples for t in layer)
        assert hits == (0 if (i,j) in pairs else 3)
    # In signed tail coordinates the three frame axes have row and column
    # sums one. Each row below is three times the corresponding unit vector.
    frame = sorted({tuple(s*q[j+8]//2 for j,s in enumerate(signs)) for p,q in rows
                    if any(p) and any(q) and sum(s*v for s,v in zip(signs,q[8:]))==6})
    assert len(frame)==3
    assert all(sum(u)==3 for u in frame) and all(sum(v)==3 for v in zip(*frame))
    assert all(sum(a*b for a,b in zip(u,v))==9*(i==j)
               for i,u in enumerate(frame) for j,v in enumerate(frame))
    for u,v in combinations(frame,2):
        assert (zeros, (0,)*8+tuple(2*s*(a+b) for a,b,s in zip(u,v,signs))) in rows
    # A head sign flip changes no tail coordinates. Check that the peak
    # with positive heads is feasible in the original quadratic field.
    contacts = 0
    for p,q in rows:
        assert not any(q[:8])
        a = 4*sum(p[:8]) + 6*sum(s*v for s,v in zip(signs,q[8:])) - 72
        b = -sum(p[:8]) + 3*sum(s*v for s,v in zip(signs,p[8:]))
        if a==0 or b==0 or (a>0)==(b>0):
            assert a<=0 and b<=0
        else:
            assert (a*a > 2*b*b) == (a<0)
        contacts += (a,b)==(0,0)
    assert contacts==27
    # If L+3B ≥ 1/8 then 9∑h+14∑signed(t) ≤ 24+9√2/2−1/8.
    # The upper approximation to √2 enlarges this halfspace.
    assert 577**2>2*408**2
    return tuple(8*408*v for v in ([9]*8+[14*s for s in signs])), (8*24-1)*408+36*577
