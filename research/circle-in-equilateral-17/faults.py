"""Negative controls. No file is changed. Use Python 3.10 or later."""
from verify import *
import independent
from copy import deepcopy

def reject(f):
    try:
        f()
    except ValueError as err:
        return str(err)[:110]
    raise RuntimeError('accepted damaged data')

def main():
    cert,data=read()
    shapes=independent.reference_shapes()
    check(shapes==NEAR,'reference map mismatch')
    negatives={}
    def test(name,m,ops):
        a=reject(lambda:replay(m,ops,Counter()))
        b=reject(lambda:independent.replay(m,ops,shapes))
        negatives[name]=[a,b]
    m,ops=cert[0]
    test('truncated',m,ops[:-1])
    test('trailing',m,ops+[ops[-1]])
    test('reserved tag',m,[0xf0000000]+ops[1:])
    test('same cell',m,ops[:-1]+[25<<27])
    i=ops[0]>>27
    test('missing label',m^(1<<i),ops)
    test('outside cut',m,[ops[0]&~524287]+ops[1:])
    test('forged conflict',m,[(25<<27)+(0<<5)+4])
    k=(ops[0]>>19)&7
    center=box(i)[k%3]+R//2
    test('overstated cut',m,[(ops[0]&~524287)+center]+ops[1:])
    for m,w in cert:
        if w[-1]>>27==27:
            z=w[-1]-(27<<27)
            test('wrong neighborhood '+str(z),m,w[:-1]+[(27<<27)+(z+6)%18])
        if any(x>>27==26 for x in w):
            p=next(t for t,x in enumerate(w) if x>>27==26)
            test('missing fork child',m,w[:p+1]+w[-1:])
    # Remove the obstruction which uses reference C. Its own occupancy now survives.
    remaining=[m for m,w in cert if (27<<27)+12 not in w]
    images={s|FIXED for s in supports(remaining)}
    negatives['missing obstruction']=[reject(lambda:cover(remaining)),reject(lambda:independent.covered(images))]
    for j in range(3):
        q=deepcopy(data)
        q[j][1]=[0]*len(q[j][1])
        negatives['missing dual '+str(j)]=reject(lambda:local_proof(q))
    q=deepcopy(data)
    q[2][0][0]=-1
    negatives['negative multiplier']=reject(lambda:local_proof(q))
    print(json.dumps(dict(rejected=len(negatives),tests=negatives),indent=2))
if __name__=='__main__':main()
