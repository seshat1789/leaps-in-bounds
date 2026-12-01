"""Join exact signed seed obstructions with both abstract incidence classes."""
import json
from pathlib import Path
def partition(source,projected,output):
    bad={bytes.fromhex(r['key']):r for r in json.loads(projected.read_text())}
    seen=set()
    accepted=[[0,0],[0,0]]
    excluded=[[0,0],[0,0]]
    with source.open('rb') as f,output.open('wb') as out:
        while raw:=f.read(26):
            if len(raw)!=26 or raw[25] not in (0,1):
                raise ValueError('Bad class record')
            key=raw[:24];marks,shape=raw[24:]
            r=bad.get(key)
            if r is not None:
                if key in seen or not r['proof'] or (r['marks'],r['common'])!=(marks,shape):
                    raise ValueError('Invalid or duplicate obstruction')
                seen.add(key)
                counts=excluded
            else:
                out.write(raw)
                counts=accepted
            counts[shape][0]+=1
            counts[shape][1]+=marks
    if seen!=bad.keys():
        raise ValueError('Missing projected obstruction')
    return dict(eligible=accepted,nonreal=excluded)
if __name__=='__main__':
    import sys
    print(partition(*map(Path,sys.argv[1:])))
