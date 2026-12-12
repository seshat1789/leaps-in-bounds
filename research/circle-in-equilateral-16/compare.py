"""Optional cross-check against the older public local_cert16.json.
Pass the path to the downloaded file as the sole argument.
This data is unnecessary for the proof.
"""
from pathlib import Path
import sys
import construction as c


def compare(frames):
    lo,hi=c.bracket()
    w=c.basis(c.I(c.I.lift(lo).lo,c.I.lift(hi).hi))
    side=c.L.interval(w)
    primary=c.verify()
    results=[]
    for k,(d,f,ix) in enumerate(zip(frames,c.FRAMES,[
            [1,5,14,0,2,6,9,12,13,11,10,3,7,4,8],
            [1,14,5,0,6,2,3,4,8,10,7,12,11,13,9]])):
        edges={tuple(sorted((ix[i],ix[j]))) for i,j,z in primary[k]['contacts']}
        walls={(ix[i],('vuw' if k==0 else 'uvw')[a])
               for i,axes in primary[k]['wall_axes'].items() for a in axes}
        c.require(edges==set(map(tuple,d['pairs'])) and walls==set(map(tuple,d['walls'])),'incidences')
        for z,h in zip(f,ix):
            coords=d['frame_uv'][h]
            c.require(len(coords)==2,'coordinates')
            for pos,ref in zip(z,coords[::-1] if k==0 else coords):
                t=c.form(pos).interval(w)/side-c.I.lift(c.F(ref))
                c.require(max(-t.lo,t.hi)*10**33<c.DEN,'mismatched frame position')
        c.require(c.F(d['m_lo_sq'])<c.F(c.DEN,side.hi)**2<c.F(c.DEN,side.lo)**2<c.F(d['m_hi_sq']),
                  'separation enclosure')
        results.append(dict(frame=k,coordinates=30,contacts=len(edges),walls=len(walls),in_interval=True))
    c.require(len(results)==2,'need both records')
    return results


if __name__=='__main__':
    data=c.json.loads(Path(sys.argv[1]).read_bytes())
    print(c.json.dumps(compare(data['data']),indent=2))
