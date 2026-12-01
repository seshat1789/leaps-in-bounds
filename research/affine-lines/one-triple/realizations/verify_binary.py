"""Audit signed-varint witnesses against the bit-packed canonical chirotope over Z."""
import argparse,collections,hashlib,json,time
from pathlib import Path
TRIPLES=[(a,b,c) for c in range(2,10) for b in range(1,c) for a in range(b)]
PAIRS=[(a,b) for b in range(1,9) for a in range(b)]
TRIP_IND=[(b*(b-1)//2+a,c) for a,b,c in TRIPLES]
def hash_file(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
    return h.hexdigest()
def decode_coords(buf,at):
    v=[]
    for j in range(30):
        b=buf[at];at+=1
        if b>=128:
            raw=b&127;off=7
            while True:
                b=buf[at];at+=1;raw|=(b&127)<<off
                if b<128:break
                off+=7
                if off>63:raise ValueError('coordinate overflow')
        else:raw=b
        v.append((raw>>1)^-(raw&1))
    return list(zip(v[::3],v[1::3],v[2::3])),at
def exact_key(pts):
    X=[]
    for i,j in PAIRS:
        a,b,c=pts[i];u,v,w=pts[j]
        X.append((b*w-c*v,c*u-a*w,a*v-b*u))
    expected=0
    for pos,(p,i) in enumerate(TRIP_IND):
        a,b,c=X[p];x,y,z=pts[i]
        val=a*x+b*y+c*z
        if (val==0)!=(pos==0):raise ValueError('unexpected determinant vanishing')
        expected=(expected<<1)|int(val>0)
    return expected.to_bytes(15,'big')
def run(source,folder,partial=False):
    st=time.monotonic();n=m=negative=0;rejected=0;fast=medium=deep=0
    h=hashlib.sha256();wh=hashlib.sha256();last=b'';bound=source.stat().st_size//16
    if source.stat().st_size!=16*bound:raise ValueError('source length')
    with source.open('rb') as fi:
        for start in range(0,bound,8192):
            stem=folder/f'{start:08d}'
            marker=stem.with_suffix('.done')
            if not marker.exists() and partial:break
            fields=marker.read_text().split();digest=fields[0];rows,solved,marks,f,md,d,trials,bad,limit,salt=map(int,fields[1:])
            src=fi.read(rows*16);assert rows==min(8192,bound-start) and hashlib.sha256(src).hexdigest()==digest
            h.update(src)
            buf=stem.with_suffix('.coords').read_bytes();wh.update(buf);at=0;good=nb=0;ones=0
            unresolved=[]
            for j in range(rows):
                record=src[16*j:16*(j+1)];key=record[:15];am=record[15]
                if key<=last or not 1<=am<=10:raise ValueError('source order or multiplicity')
                last=key
                yes=buf[at];at+=1
                if yes==0:unresolved.append(key.hex());nb+=1;continue
                if yes!=1:raise ValueError('invalid status')
                points,at=decode_coords(buf,at)
                if exact_key(points)!=key:raise ValueError(f'wrong witness at {start+j}')
                good+=1;ones+=am
            hard=[json.loads(line)['key'] for line in stem.with_suffix('.hard.jsonl').open()]
            assert at==len(buf) and (good,ones)==(solved,marks) and hard==unresolved and f+md+d==good
            n+=rows;m+=ones;negative+=nb;fast+=f;medium+=md;deep+=d;rejected+=bad
    return dict(complete=n==bound,rows=n,verified=n-negative,unresolved=negative,marking_orbits=m,fast=fast,medium=medium,deep=deep,rejected_floating_candidates=rejected,canonical_records_sha256=h.hexdigest(),coordinates_sha256=wh.hexdigest(),seconds=round(time.monotonic()-st,3))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('records',type=Path);p.add_argument('coordinates',type=Path);p.add_argument('--partial',action='store_true');p.add_argument('--output',type=Path)
    a=p.parse_args();result=run(a.records,a.coordinates,a.partial)
    s=json.dumps(result,indent=2);print(s)
    if a.output:a.output.write_text(s+'\n')
