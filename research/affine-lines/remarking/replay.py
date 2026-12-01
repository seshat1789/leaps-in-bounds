"""Replay the affine nine-line horizon re-marking bound from pinned local inputs."""
import argparse
import collections
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path
from combine_colors import combine
from structure_mass import measure
from calibrate import read_blocks

HERE=Path(__file__).resolve().parent
PINS={
    "parents":"57e9e3b57c604bfd4bdf634c96abfd973e44cc35231192b9e847f7e71d1c2fbd",
    "orders":"2ca4cae2a4682076cb54eac9e797702b470e1a940129e99c27f8895610afb700",
    "paired":"6f86af05d7b635dab455052f0e261ff10325d22e788670a24bc79c6ff0678cc0",
    "extras":"c80ae45f257c73055ef5b2400297352e9dec4e8ec8f6210d66393a1b822ec2b8",
    "membership":"78c3aeac60d86e48efe56c0d782ea22af63c141809abfc9d0b0b18d29a8c207d",
    "generic":"8bf5482fc3278b947aad685a471e26000d2763ed5ec8c0b8ae2b517e55147f57",
    "vertices":"b59c9d314686d05490c5b6bc970a6ea2654dff53ef2a28a4b119222353e1fd5e",
}

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
    return h.hexdigest()
def pinned(p,expected):
    if digest(p)==expected:return
    # Text transfers can change only newline encoding. Check the original
    # normalized stream and its CRLF variant against the published file hash.
    if p.suffix=='.txt':
        a=hashlib.sha256();b=hashlib.sha256()
        with p.open('rb') as f:
            for row in f:
                line=row.rstrip(b'\r\n')
                if b'\r' in line:raise ValueError(f'embedded CR in {p}')
                a.update(line+b'\n');b.update(line+b'\r\n')
        if expected in (a.hexdigest(),b.hexdigest()):return
    raise ValueError(f'unexpected checksum for {p}')
def make_templates(parents,cache):
    ids={};binary=bytearray()
    for line in parents.read_text().splitlines():
        if len(line)!=84 or set(line)-set('+-0'):raise ValueError('invalid chirotope')
        pattern=line.replace('+','1').replace('-','1')
        binary+=struct.pack('<H',ids.setdefault(pattern,len(ids)))
    if len(binary)!=921558 or len(ids)!=4025:raise ValueError('catalogue mismatch')
    (cache/'templates.txt').write_bytes(('\n'.join(ids)+'\n').encode('ascii'))
    (cache/'template-ids.u16').write_bytes(binary)
def freeze(cache,paths,extra,ids):
    output=cache/'manifest';output.mkdir(exist_ok=True)
    records=b''.join(struct.pack('<Qq',k,w) for k,w in sorted(extra.items()))
    additional=output/'additional.bin';additional.write_bytes(records)
    info={'mask_parents':len(ids),'mask_rows_index_sha256':hashlib.sha256(b''.join(struct.pack('<I',i) for i in sorted(ids))).hexdigest(),'masks':[{'path':p.relative_to(cache).as_posix(),'sha256':digest(p)} for p in paths],'additional':'additional.bin','additional_sha256':digest(additional),'additional_weight_keys':len(extra),'FMM_normalized_parents_sha256':PINS['parents'],'templates_sha256':digest(cache/'templates.txt'),'source_sha256':PINS}
    (output/'manifest.json').write_text(json.dumps(info,indent=2))
def audit_population(folders,hist,orders):
    expected=collections.Counter();numerator=0
    groups=struct.unpack('<460779H',orders.read_bytes())
    for line in hist.open():
        i,*fields=map(int,line.split())
        if i==460778:continue
        n=sum(fields);expected[i//2048]+=n;numerator+=n*(144//groups[i])
    actual={}
    for folder in folders[:1]:
        for p in folder.glob('*.txt'):
            _start,_end,step,block=map(int,p.stem.split('-'))
            assert step==1 and block not in actual
            with p.open() as f:tag,n,total=next(f).split()
            assert tag=='#';actual[block]=int(total)
    assert actual==dict(expected) and sum(actual.values())==655748013
    weights,_,ids,raw=read_blocks(folders[0])
    assert len(ids)==460777 and raw==655748013 and sum(weights.values())==numerator
    maskvalue=sum(w for folder in folders for p in folder.glob('*.masks') for _,w in struct.iter_unpack('<Qq',p.read_bytes()))
    assert maskvalue==numerator
    return {'native_rows':len(ids),'raw_exact_suffixes':raw,'group_weight_numerator_144':numerator,'matched_blocks':len(actual)}
def aggregate(cache,folders,parents,orders,inputs,membership):
    markers=cache/'canonical-marking-counts.txt'
    summary={}
    def receive(paths,extra,idx):
        if len(idx)!=460777:raise ValueError('incomplete native census')
        freeze(cache,paths,extra,idx)
        raw,lower,unmarked,short=measure(paths,extra,cache,cache/'incidence-canonical-cache')
        markers.write_text(''.join(f'{h:x} {c} {x}\n' for (h,c),x in sorted(lower.items())))
        Path(str(markers)+'.unmarked').write_text(''.join(f'{h:x} {x}\n' for h,x in sorted(unmarked.items())))
        Path(str(markers)+".short").write_text("".join(f"{h:x} {c} {x}\n" for (h,c),x in sorted(short.items())))
        summary.update(raw)
    result=combine(cache,folders,membership,parents,orders,inputs,mass_callback=receive,canonical=markers,long_buckets=HERE/"long-buckets.txt")
    result['incidence_canonical']=summary
    result['population']=audit_population(folders,membership,orders)
    result['recommended_lower']=max(result['lower'],result['with_deficit'],result['with_disjoint_long_buckets'])
    # Exact long-flat counts may independently replace that entire disjoint
    # stratum: k=5..9 includes the marked near-pencil; add all-parallel once.
    short=sum(summary['by_largest_flat'].get(k,0) for k in (3,4))
    result['with_external_long_flat']=3111341+short+3243724+36206+356+11+2+1
    return result
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('paired','extras','parents','orders','membership','inputs','cache'):
        parser.add_argument('--'+name,required=True,type=Path)
    parser.add_argument('--csc',default='csc')
    parser.add_argument('--runner',help='e.g. mono on Linux')
    args=parser.parse_args()
    cache=args.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    for name in PINS:
        p=(args.inputs/(name+'.u16')) if name in ('generic','vertices') else getattr(args,name)
        pinned(p,PINS[name])
    pinned(HERE/"long-buckets.txt","b7d65daec68b8c03c9cffdd976ec7463d50a2d488b9ab0c8f4810454c2839f15")
    make_templates(args.parents,cache)
    exe=cache/'RemarkMasks.exe'
    cmd=[args.csc,'-optimize+','-r:System.Numerics.dll','-out:'+str(exe),str(HERE/'SweepCore.cs'),str(HERE/'RemarkMasks.cs')]
    subprocess.run(cmd,check=True)
    blocks=cache/'blocks'
    launch=([args.runner] if args.runner else [])+[str(exe),str(args.paired),str(args.extras),str(args.orders),str(blocks),'0','460779','1',str(cache/'template-ids.u16')]
    subprocess.run(launch,check=True)
    results=aggregate(cache,[blocks],args.parents,args.orders,args.inputs,args.membership)
    reference=HERE/'reference.json'
    if reference.exists():
        for key,value in json.loads(reference.read_text()).items():
            if json.loads(json.dumps(results.get(key)))!=value:raise ValueError(f'{key} differs from reference')
    (cache/'result.json').write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2))
if __name__=='__main__':main()
