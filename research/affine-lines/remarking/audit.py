"""Independent exact geometry and signed projective canonicalization, on a distributed control."""
import argparse,collections,json,random,struct,subprocess
from pathlib import Path
from calibrate import read_blocks,encode,TRIPLES
from reference_cells import cells,pairs
HERE=Path(__file__).parent
def run(a):
    g=struct.unpack('<460779H',a.orders.read_bytes())
    ww,oo,seen,total=read_blocks(a.cache/'audit-blocks',50000)
    w=collections.Counter();o=collections.Counter();rows=[];raw=0
    signs=a.parents.read_text().splitlines()
    with a.paired.open() as one,a.extras.open() as two:
        for aa,bb in zip(one,two,strict=True):
            i=int(aa.split(' ',1)[0])
            if i not in seen:continue
            result=set()
            for row in (aa,bb):
                j,*v=map(int,row.split());assert i==j
                for off in (0,27):
                    pt=[tuple(v[k:k+3]) for k in range(off,off+27,3)]
                    result.update(cells(pt))
            raw+=len(result)
            count=collections.Counter();old=[0]*10
            for sign,t in zip(signs[i],TRIPLES):
                if sign=='0':
                    for v in t:old[v]+=1
            for pos,z in sorted(result):
                d=old.copy()
                for k,(a1,b1) in enumerate(pairs):
                    if z>>k&1:d[a1]+=1;d[b1]+=1;d[9]+=1
                H=encode(d);count[H,d[9]]+=1
                suffix=''.join('0' if z>>k&1 else '+' if pos>>k&1 else '-' for k in range(36))
                rows.append([i,signs[i]+suffix,format(H,'x'),d[9],g[i]])
            for key,amount in count.items():w[key]+=amount*(144//g[i]);o[key]+=(amount+g[i]-1)//g[i]
    assert (w,o,raw)==(ww,oo,total) and raw==15299 and len(seen)==10
    sample=a.cache/'audit-arrangements.json';sample.write_text(json.dumps(rows))
    proc=subprocess.run([a.node,HERE/'audit-orientations.cjs',sample],check=True,text=True,capture_output=True)
    observed=json.loads(proc.stdout)
    assert observed['projectiveClasses']==13092 and observed['exactMarkingOrbits']==130732
    print(json.dumps({'raw':raw,'degreeBuckets':len(w),'oriented':observed},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ('paired','extras','parents','orders','cache'):p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--runner',help='e.g. mono on Linux')
    a=p.parse_args()
    subprocess.run(([a.runner] if a.runner else [])+[a.cache/'RemarkMasks.exe',a.paired,a.extras,a.orders,a.cache/'audit-blocks','0','460779','50000',a.cache/'template-ids.u16'],check=True)
    run(a)
