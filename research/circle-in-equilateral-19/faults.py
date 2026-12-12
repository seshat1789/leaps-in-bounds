"""Cross-check the reference maps and try invalid certificates in memory."""
from copy import deepcopy
import json
import lzma
import independent as second
import local_audit
import local_check
import verify as first


def reject(f):
    try:
        f()
    except ValueError as exc:
        return str(exc)[:96]
    raise RuntimeError('accepted damaged certificate')


def main():
    core,stats=first.certified()
    shapes=core['reference_shapes']
    edges,walls,zones=local_audit.coordinates()
    first.check(shapes==zones and json.dumps(edges)==json.dumps(core['contacts']), 'maps/contacts')
    first.check(walls==[(i,t) for i in sorted(core['wall_axes']) if i not in (7,13,17)
                        for t in core['wall_axes'][i]],'wall rows')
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
                    samples.setdefault('local',(m,w,j))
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
    m,w,j=samples['local']
    test('wrong local case',m,w[:j]+[(27<<27)+((w[j]+1)&3)]+w[j+1:])
    test('premature local case',m,[w[j]])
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
    for name,value in [('zero objective',[0]*len(data[0])),('negative weight',[-1]+data[0][1:]),
                       ('noninteger weight',[True]+data[0][1:])]:
        bad=[value]+data[1:]
        tests[name]=[reject(lambda:local_check.verify(bad,core)),
                     reject(lambda:local_audit.audit_weights(bad,edges,walls))]
    print(json.dumps(dict(rejected=len(tests),tests=tests),indent=2))


if __name__=='__main__':
    main()
