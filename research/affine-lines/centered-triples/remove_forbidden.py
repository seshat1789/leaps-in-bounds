"""Verify exact signed obstruction records and remove them from an input stream."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct

record=struct.Struct('<iQQBB')
def filter_records(source,forbidden,out):
    bad=forbidden.read_bytes()
    blocked={row for row in record.iter_unpack(bad)}
    if len(blocked)*record.size!=len(bad):raise ValueError('Duplicate forbidden record')
    seen=set()
    n=m=0
    with source.open('rb') as old,out.open('wb') as new:
        while chunk:=old.read(record.size*65536):
            keep=bytearray()
            for idx,v in enumerate(record.iter_unpack(chunk)):
                if v in blocked:
                    if v in seen:raise ValueError('Duplicate obstruction in input')
                    seen.add(v)
                else:
                    n+=1;m+=v[3]
                    keep.extend(chunk[idx*record.size:(idx+1)*record.size])
            new.write(keep)
    if seen!=blocked:raise ValueError('Missing forbidden input types')
    print(json.dumps(dict(retained=n,retainedMarks=m,excluded=len(seen),excludedMarks=sum(v[3] for v in seen),
                          eligibleSha256=hashlib.sha256(out.read_bytes()).hexdigest())))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('source','forbidden','out'):p.add_argument(k,type=Path)
    a=p.parse_args();filter_records(a.source,a.forbidden,a.out)
