"""Recompute all signed cofactors with Python integers and reconcile the native hard stream."""
from pathlib import Path
from itertools import combinations
import argparse,hashlib,json

def signed(f):
    p=0;z=0
    while True:
        byte=f.read(1)
        if not byte:raise EOFError
        x=byte[0];z+=(x&127)<<p
        if x<128:return (z>>1)^-(z&1)
        p+=7

def verify(input_file,folder):
    triples=sorted(combinations(range(10),3),key=lambda t:t[::-1])
    solved=marks=unresolved=0;sha=hashlib.sha256()
    with input_file.open('rb') as rows,(folder/'coords.bin').open('rb') as coordinates,(folder/'hard.bin').open('rb') as hard:
        while record:=rows.read(18):
            assert len(record)==18
            tag=coordinates.read(1)
            if tag==b'\0':
                assert hard.read(18)==record
                unresolved+=1;continue
            assert tag==b'\1'
            points=[[signed(coordinates) for _ in range(3)] for _ in range(10)]
            zeros=[];code=bytearray(15)
            for h,(i,j,k) in enumerate(triples):
                a,b,c=points[i];d,e,f=points[j];g,l,m=points[k]
                det=a*e*m+b*f*g+c*d*l-c*e*g-b*d*m-a*f*l
                if det>0:code[h//8]|=128>>(h%8)
                if det==0:zeros.append(h)
            assert zeros==[0,1,2,3,record[0]] and code==record[1:16]
            solved+=1;marks+=record[16];sha.update(record)
        assert not hard.read(1) and not coordinates.read(1)
    return dict(exact=solved,markings=marks,unresolved=unresolved,acceptedKeySha256=sha.hexdigest())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('folder',type=Path)
    args=p.parse_args();out=verify(args.input,args.folder)
    (args.folder/'check.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
