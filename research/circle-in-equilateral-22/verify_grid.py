"""Replay a t22a grid certificate using only Python's standard library.

Run python -B verify_grid.py. Pair cuts and LP cuts use integers with the
continuous variables constrained to the coordinate-sum plane. The local
inclusion also uses exact arithmetic, in the field of the construction.
"""
from pathlib import Path
from collections import Counter
import json,itertools,sys
import boundary as geom
import check22 as grid
import verify_dual as dual
import branchcheck as branch
import zones,census

root=Path(__file__).resolve().parent
def read(name):return json.loads((root/name).read_bytes(),object_pairs_hook=dual.unique_keys)
def require(ok,why):
    if not ok:raise ValueError(why)
def coordinate_table():
    a,_,_,_,_,_,p,_,_=geom.frame()
    L=4+2*a
    S=grid.S
    require(grid.V*L*L < S*S < (grid.V+1)*L*L,'threshold')
    require(grid.R**2 < grid.V,'cell too wide')
    boxes=grid.initial_boxes((1<<36)-1)
    sites={}
    zref=zones.reference()
    for site,(x,y) in p.items():
        triple=(2*y/geom.R3,a+x-y/geom.R3,4+a-x-y/geom.R3)
        coords=tuple(t*S/L for t in triple)
        require(sum(coords)==S and min(coords)>=0,'field geometry')
        candidates=[i for i,b in boxes.items() if all(b[k]<=v<=b[k+3]for k,v in enumerate(coords))]
        require(len(candidates)==1 and candidates[0]not in sites,'reference cell')
        i=candidates[0]
        require(all(t.lo<=v<=t.hi for t,v in zip(zref[site],coords)),'template interval')
        sites[i]=(site,x,y)
    base=dict(zones.templates())[0,1,2]
    require({i:d[0] for i,d in sites.items()}=={i:d[0] for i,d in base.items()},'frame cells')
    require(set(grid.CORNERS)<=set(sites) and len(sites)==20,'frame population')
    # One contact to the rest of the frame prevents reversing each corner
    # replacement inside its open unit sector. No loose site is needed.
    for i in grid.CORNERS:
        require(any(geom.dist2(sites[i][1:],sites[j][1:])==1
                    for j in sites if j not in grid.CORNERS),'corner without contact')
    return L,sites

def locality(b,L,sites):
    """Test every actual vertex and both signs of both Cartesian coordinates."""
    S=grid.S
    for i,(_,x,y) in sites.items():
        pts=grid.vertices(b[i])
        require(pts,'empty local cell')
        for u,v,w in pts:
            X=2+(v-w)*L/(2*S)
            Y=u*L*geom.R3/(2*S)
            for delta in (X-x,Y-y):
                require(-1<=20*delta<=1,'outside the certified local zone')

def tree(packet,geomref):
    require(set(packet)=={'mask','proof'} and type(packet['mask'])is int,'tree header')
    m=packet['mask']
    L,sites=geomref
    require(m.bit_count()==22 and all(m>>i&1 for i in sites),'missing frame cells')
    stats=Counter()
    def visit(b,records,d):
        stats['nodes']+=1
        stats['height']=max(stats['height'],d)
        require(isinstance(records,list) and records,'empty proof')
        for num,item in enumerate(records):
            require(isinstance(item,list)and item,'invalid record')
            last=num+1==len(records)
            op=item[0]
            if op=='fork':
                require(last and len(item)==6 and branch.ints(item[1:4],3),'invalid split')
                _,i,k,t,left,right=item
                require(i in b and 0<=k<3 and b[i][k]<t<b[i][k+3],'split outside box')
                stats['splits']+=1
                visit({**b,i:grid.cut(b[i],k+3,t)},left,d+1)
                visit({**b,i:grid.cut(b[i],k,t)},right,d+1)
                return
            if op=='local':
                require(last and len(item)==1,'invalid local marker')
                locality(b,L,sites)
                stats['local']+=1
                return
            if op=='trim':
                require(len(item)==2 and item[1],'invalid pair batch')
                b=branch.trim_step(b,item[1])
                stats['pair_operations']+=len(item[1])
            elif op=='lp':
                require(len(item)==3 and item[2],'invalid dual batch')
                rows,weights=item[1:]
                require(set(range(len(rows)))=={k for _,ws in weights for k,_ in ws},'unreferenced cut')
                b=branch.lp_step(b,rows,weights)
                stats['linear_batches']+=1
                stats['multipliers']+=sum(len(w)for _,w in weights)
            else:raise ValueError('unknown proof record')
            if b is None:
                require(last,'data after contradiction')
                stats[op+'_closed']+=1
                return
        raise ValueError('open branch')
    visit(grid.initial_boxes(m),packet['proof'],0)
    return dict(stats)

def verify(packet,catalog,weights):
    if not __debug__:raise ValueError('Run without -O')
    local=dual.verify(weights,1000)
    require(local['closed_radius']=='1/20' and local['signed_directions']==204,'radius contract')
    summary=census.verify(catalog)
    group,frames,masks=census.domain()
    require({census.image(packet['mask'],g)for g in group}==set(summary['survivors']),'orbit')
    checked=tree(packet,coordinate_table())
    return dict(local=local,tree=checked,census=summary)
if __name__=='__main__':
    data=verify(read('tree-2-4.json'),read('census.json'),read('weights.json'))
    encoded=json.dumps(data,sort_keys=True,indent=2)+'\n'
    if sys.argv[1:]==['--record']:(root/'grid-receipt.json').write_bytes(encoded.encode())
    else:require(json.loads(encoded)==read('grid-receipt.json'),'receipt mismatch')
    print(encoded)
