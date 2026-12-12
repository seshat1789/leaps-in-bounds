"""Check the equality argument using the exact reference frames in the parent directory."""
import hashlib
from itertools import combinations, permutations
import json
from pathlib import Path
import sys
import tiling as tile

PARENT=Path(__file__).resolve().parents[1]
PIN={
    "cover.json.gz": "f54fb145fc8abb8e4b7d9b12a9091c453df718c119778ac35cb04aba373d1cdb",
    "independent.py": "8ca6c1cfea7356f894c3690a54837627b1f830d9212db9dfd419e77a66cc30f6",
    "local_audit.py": "0f081211a97e078af6532f2b44b78ec5765872747d392a7a42821cda209cf424",
    "local_check.py": "ac1f1f4e589ae7a4feefb5ef270987dc99d4c9a132eec9c523bc2671448d6102",
    "verify.py": "32702dc3733c448eb529d3afcd0554c73c713f711008b716cfcfec037a6f8259",
    "weights.json": "b92e7e9936307c6670b581c8448eb628a351cc7262ed4ccd23c5ecc5ad6f7a7b"
}
for path,sha in PIN.items():
    tile.need(hashlib.sha256((PARENT/path).read_bytes()).hexdigest()==sha,'changed input',path)
sys.path.insert(0,str(PARENT))
import local_check as lc
import local_audit as other
import verify

def oriented(points):
    return {frozenset(tuple(point[t] for t in perm) for point in points)
            for perm in permutations(range(3))}

def noncorners(core):
    # All sum-plane coordinates use sixths here, m+n sqrt(3) over 6.
    return frozenset(tuple((2*a,2*b)for a,b in p)for label,p in core.items()
                     if label not in lc.CORNERS)

def check_geometry():
    result={}
    types={}
    summaries={}
    for name,core,points in zip('ABC',lc.CORES,other.cartesian_figures()):
        contacts=list(lc.contacts(core))
        for vertex in lc.CORNERS:
            tile.need(any(vertex in (i,j) and (i not in lc.CORNERS or j not in lc.CORNERS)
                          for i,j,c in contacts),'unsupported vertex')
        group=oriented(noncorners(core))
        reference=frozenset(other.faces(q) for q in points)
        direct=frozenset(tuple((2*a,2*b)for a,b in p)for p in core.values())
        tile.need(direct==reference,'reference inconsistency')
        if name=='A':
            rotated=frozenset(other.faces(q) for q in tile.POINTS)
            tile.need(rotated in oriented(direct),'base orientation')
        for s in group:
            tile.need(s not in types,'coincident frames')
            types[s]=name
        counts=[len(group),len(next(iter(group))),len(contacts),
                sum(t==lc.Z for p in core.values() for t in p)]
        summaries[name]=counts
    tile.need(summaries=={'A':[3,13,26,14],'B':[6,14,27,15],'C':[3,14,29,14]},summaries)
    minima={}
    pairs=set()
    for a,b in combinations(types,2):
        tag=''.join(sorted((types[a],types[b])))
        u=len(a|b)
        minima[tag]=min(minima.get(tag,100),u)
        tile.need(u>14,'ambiguous template')
        if u<=15:
            tile.need(bool(a&b),'disjoint templates')
            pairs.add(a|b)
    tile.need(all(len(a|b|c)>15 for a,b,c in combinations(types,3)),'three templates fit')
    for union in pairs:
        contained=[q for q in types if q<=union]
        tile.need(len(contained)==2 and len(union)==15,'pair count')
        # Brute check of every single deletion in these possible 15-sets.
        tile.need(any(not any(q<=union-{x} for q in types)for x in union),'all deletions fit')
    return dict(orbit_size_nonvertices_contacts_walls=summaries,minimum_unions=minima,
                distinct_templates=len(types),fifteen_sets_with_two_templates=len(pairs))

def run():
    # The metric comparison is strict, so all pair exclusions apply at equality.
    S,V=verify.S,verify.V
    gap=2*S*S-6*V
    tile.need(gap>0 and gap**2>3*S**4,'strict separation threshold')
    cert,weights=verify.read()
    global_proof=verify.verify(cert,weights)
    local=other.audit(weights)
    tile.need(global_proof['records']==279,'tree count')
    tile.need(sum(t['directions']for t in local)==246,'local directions')
    for first,second in zip(global_proof['local'],local):
        tile.need(first['max_numerator']==second['maximum_numerator']<10**9,'contraction')
    return dict(metric_gap_certificate=gap**2-3*S**4,
                contractions=[t['maximum_numerator'] for t in local],
                geometry=check_geometry(),subdivision=tile.run())
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2))
