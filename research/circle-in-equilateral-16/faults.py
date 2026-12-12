"""Cross-check the reference maps and try invalid certificates in memory."""
from copy import deepcopy
import json
import lzma
import independent as second
import alternate
import construction
from fractions import Fraction
import local_check
import verify as first


def reject(f):
    try:
        f()
    except ValueError as exc:
        return str(exc)[:96]
    raise RuntimeError('accepted damaged certificate')


def main():
    shapes,stats=first.certified()
    primary=construction.verify()
    second_data=alternate.verify()
    zones=[z for c in second_data for z in c['reference_shapes']]
    first.check(shapes==zones,'map mismatch')
    for a,b in zip(primary,second_data):
        first.check(a['wall_axes']==b['wall_axes'] and a['contacts']==b['contacts'],'geometry mismatch')
        l,r=map(Fraction,a['center_triangle_side_interval'])
        x,y=map(Fraction,b['center_triangle_side_interval'])
        first.check(x<l<r<y,'interval mismatch')
    tests={}
    def test(name,m,w):
        tests[name]=[reject(lambda:first.tree([m,w],shapes)),reject(lambda:second.replay(m,w,zones))]
    masks=[]
    samples={}
    with lzma.open(first.HERE/'cover.json.xz','rt',encoding='utf-8') as f:
        for line in f:
            m,w=json.loads(line)
            if 'base' not in samples: samples['base']=(m,w)
            local=False
            for j,x in enumerate(w):
                if type(x) is list:
                    if x[1][0][0]==-1:
                        samples.setdefault('deny',(m,w,j))
                    else:
                        samples.setdefault('step',(m,w,j))
                elif x>>27==27:
                    samples.setdefault('local'+str((x&31)//6),(m,w,j))
                    local=True
                elif x>>27==26:
                    samples.setdefault('split',(m,w,j))
            if not local: masks.append(m)
    m,w=samples['base']
    test('truncated',m,w[:-1])
    test('trailing',m,w+w[-1:])
    test('self comparison',m,w[:-1]+[25<<27])
    test('noninteger tag',m,[float(w[0])]+w[1:])
    test('unknown tag',m,[31<<27]+w[1:])
    test('unoccupied label',m^(1<<(w[0]>>27)),w)
    test('distant pair',m,[(25<<27)+4])
    t=w[0]
    k=(t>>19)&7
    end=first.initial(t>>27)[(k+3)%6]
    test('overstated trim',m,[(t&~524287)+end]+w[1:])
    m,w,j=samples['split']
    test('incomplete fork',m,w[:j+1])
    test('invalid split axis',m,w[:j]+[w[j]|(3<<19)]+w[j+1:])
    for id in ('0','1'):
        m,w,j=samples['local'+id]
        test('wrong local case '+id,m,w[:j]+[(27<<27)+(w[j]+6)%12]+w[j+1:])
        test('premature local case '+id,m,[w[j]])
    m,w,j=samples['deny']
    broken=deepcopy(w)
    broken[j][1]=[[-1,[]]]
    test('empty dual',m,broken)
    broken=deepcopy(w)
    broken[j][1][0][1][0][1]=-1
    test('negative multiplier',m,broken)
    m,w,j=samples['step']
    broken=deepcopy(w)
    broken[j][0][0][2:]=[0,0,1]
    test('false supporting plane',m,broken)
    broken=deepcopy(w)
    broken[j][1][0][1][0][0]=len(w[j][0])
    test('unknown row',m,broken)
    broken=deepcopy(w)
    broken[j][1][0][0]=150
    test('unknown target',m,broken)
    images={sum(1<<p[i] for i in second.CELLS if (m>>i)&1)
            for m in masks for p in second.SYMMETRIES}
    tests['missing local tree']=[reject(lambda:first.cover(masks)),reject(lambda:second.coverage(images))]
    data=json.loads((first.HERE/'weights.json').read_bytes())
    for k in range(2):
        row=data[k][0]
        for name,value in [('zero objective',[0]*len(row)),('negative weight',[-1]+row[1:]),
                           ('noninteger weight',[True]+row[1:])]:
            bad=[value]+data[k][1:]
            tests[name+' '+str(k)]=[reject(lambda:local_check.check_rows(primary[k],bad)),
                                   reject(lambda:second.local_bounds(second_data[k],bad))]
    rep=deepcopy(second_data[1])
    rep['reference_shapes'][-1]=rep['reference_shapes'][0]
    tests['duplicated orientation']=[reject(lambda:local_check.overlap(shapes[:11]+shapes[:1])),
                                     reject(lambda:second.check_shapes(rep))]
    print(json.dumps(dict(rejected=len(tests),tests=tests),indent=2))


if __name__=='__main__':
    main()
