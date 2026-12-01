"""Merge all triangle keys, validate their marking data and subtract proved exclusions."""
from pathlib import Path
import hashlib,json,os,sys
import numpy as np
cache=Path(os.environ['TRIANGLE_CACHE'])
folder=cache/sys.argv[1]
output=cache/sys.argv[2];output.mkdir(exist_ok=True)
data=np.concatenate([np.fromfile(p,dtype='V25') for p in sorted(folder.glob('*.bin'))])
abstract=np.unique(data)
excluded=np.fromfile(cache/'forbidden.bin',dtype='V25')
keys=abstract.view('u1').reshape(-1,25)[:,:24].copy().view('V24')
if len(np.unique(keys))!=len(abstract):raise ValueError('conflicting orbit data on a key')
negative=np.intersect1d(abstract,excluded,assume_unique=True)
eligible=np.setdiff1d(abstract,excluded,assume_unique=True)
if sys.argv[1]=='chunks':
    receipt=[json.loads(p.read_text()) for p in sorted(folder.glob('*.json'))]
    if len(negative)!=len(excluded):raise ValueError('excluded key absent from abstract census')
    if [(r['i'],r['end']) for r in receipt]!=[(i,min(i+64,54239)) for i in range(0,54239,64)]:raise ValueError('parent coverage')
    if sum(r['raw'] for r in receipt)!=9238118:raise ValueError('raw extension count')
report={}
for name,rows in [('abstract',abstract),('forbidden',negative),('eligible',eligible)]:
    dest=output/(name+'.bin');rows.tofile(dest);flags=rows.view('u1').reshape(-1,25)[:,24]
    group,count=np.unique(flags%16,return_counts=True)
    report[name]={'classes':len(rows),'markings':int((flags>>4).sum()),'groups':{int(k):int(v) for k,v in zip(group,count)},'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
(output/'counts.json').write_text(json.dumps(report,indent=2))
if sys.argv[1]=='chunks':
    expected=json.loads((Path(__file__).parent/'reference.json').read_text())
    if report!=expected['census']:raise ValueError('full canonical census changed')
print(json.dumps(report))
