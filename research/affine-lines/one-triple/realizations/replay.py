"""Construct integer coordinates for every eligible canonical one-triple type."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
from verify_binary import run as audit
HERE=Path(__file__).parent.resolve()
PINS={'abstract':'badcb6fc7adff7134bd75d7507afe957b36c8d42b4af9f75cd27e2659d078a3a','eligible':'6273c3c23470b52e902226959d01d8a670cebbb2895774a0f8b9be3974e0a1a6','forbidden':'6d900f002bbceeb86a60dfba78a2795047a9180f98442dc0ac4607faeebb5be9'}
def partition(paths):
    for k,v in paths.items():
        if hashlib.sha256(v.read_bytes()).hexdigest()!=PINS[k]:raise ValueError(f'{k} input checksum')
    bad=0;good=0;bmarks=gmarks=0
    with paths['abstract'].open('rb') as aa,paths['eligible'].open('rb') as ee,paths['forbidden'].open('rb') as ff:
        neg=ff.read(16);last=b''
        for v in iter(lambda:aa.read(16),b''):
            if len(v)!=16 or last>=v[:15] or not 1<=v[15]<=10:raise ValueError('canonical record')
            last=v[:15]
            if v==neg:
                bad+=1;bmarks+=v[15];neg=ff.read(16)
            else:
                if ee.read(16)!=v:raise ValueError('partition')
                good+=1;gmarks+=v[15]
        if neg or ee.read(1):raise ValueError('trailing canonical records')
    if (good,bad,gmarks,bmarks)!=(2437321,2452,24367151,24427):raise ValueError('census totals')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('abstract','eligible','forbidden','cache'):p.add_argument('--'+name,required=True,type=Path)
    p.add_argument('--csc',default='csc');p.add_argument('--runner',help='e.g. mono on Linux')
    p.add_argument('--attempts',type=int,default=160000);p.add_argument('--salt',type=int,default=0)
    a=p.parse_args();partition({k:getattr(a,k) for k in PINS})
    cache=a.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    exe=cache/'Realize.exe'
    subprocess.run([a.csc,'-optimize+','-r:System.Numerics.dll','-out:'+str(exe),HERE/'Realize.cs',HERE/'Binary.cs'],check=True)
    launch=([a.runner] if a.runner else [])+[exe,'binary',a.eligible,cache/'coordinates',str(a.attempts),'0','2437321',str(a.salt)]
    subprocess.run(launch,check=True)
    result=audit(a.eligible,cache/'coordinates')
    (cache/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    if not result['complete'] or result['verified']!=2437321 or result['marking_orbits']!=24367151:
        raise ValueError('incomplete witness set; unsolved searches remain inconclusive')
if __name__=='__main__':main()
