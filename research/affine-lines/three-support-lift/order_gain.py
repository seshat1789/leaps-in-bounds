from collections import defaultdict
from fractions import Fraction as Q
from math import ceil
def correction(old,partial):
    by=defaultdict(list)
    for r in partial.values():by[tuple(r['sizes'])].append(r)
    change=0
    for b in old['buckets']:
        rs=by.pop(tuple(b['sizes']),[])
        if not rs:continue
        F=b['F'];prior=Q(b['tableMass']);corr=Q(b['correction'])
        # No legacy certified symmetric keys on any such size profile.
        assert not corr and not b['certifiedSymmetric'] and Q(b['usedMass'])==prior
        newmass=prior+sum(Q(r['mass'])-Q(r['old_mass']) for r in rs)
        bound=ceil(F*newmass+sum(Q(r['correction']) for r in rs))
        # Independently use exact chambers on each selected shape, old lower mass outside them.
        alternative=sum(r['chambers'] for r in rs)+ceil(F*(prior-sum(Q(r['old_mass']) for r in rs)))
        assert bound==alternative and bound>=b['lower']
        change+=bound-b['lower']
    assert not by
    return change
