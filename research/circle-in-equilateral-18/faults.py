"""Cross-check the reference maps and try invalid certificates in memory."""
from copy import deepcopy
import json
import lzma
import independent as second
import contact_system
from fractions import Fraction as F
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
    other=contact_system.verify()
    zones=other['reference_shapes']
    first.check(shapes==zones and other['contacts']==core['contacts'] and
                core['wall_axes']==other['wall_axes'],'constructions disagree')
    a,b=map(F,core['center_triangle_side_interval'])
    u,v=map(F,other['center_triangle_side_interval'])
    first.check(a<u<v<b,'non-nested root intervals')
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
                elif x>>37==27:
                    samples.setdefault('local',(m,w,j))
                    local=True
                elif x>>37==26:
                    samples.setdefault('split',(m,w,j))
            if not local: masks.append(m)
    m,w=samples['base']
    test('truncated',m,w[:-1])
    test('trailing',m,w+w[-1:])
    test('self comparison',m,w[:-1]+[25<<37])
    test('noninteger tag',m,[float(w[0])]+w[1:])
    test('unknown tag',m,[31<<37]+w[1:])
    test('unoccupied label',m^(1<<(w[0]>>37)),w)
    test('distant pair',m,[(25<<37)+4])
    t=w[0]
    k=(t>>29)&7
    end=first.initial(t>>37)[(k+3)%6]
    test('overstated trim',m,[(t&~536870911)+end]+w[1:])
    m,w,j=samples['split']
    test('incomplete fork',m,w[:j+1])
    test('invalid split axis',m,w[:j]+[w[j]|(3<<29)]+w[j+1:])
    m,w,j=samples['local']
    test('wrong local case',m,w[:j]+[(27<<37)+((w[j]+1)&3)]+w[j+1:])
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
        tests[name]=[reject(lambda:local_check.verify_weights(core,bad)),
                     reject(lambda:second.audit_local(other,bad))]
    for name,value in [('extra row',data+data[:1]),('missing objective',data[:-1])]:
        tests[name]=[reject(lambda:local_check.verify_weights(core,value)),
                     reject(lambda:second.audit_local(other,value))]
    print(json.dumps(dict(rejected=len(tests),tests=tests),indent=2))


if __name__=='__main__':
    main()
