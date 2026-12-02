import sys
import itertools,json
from pathlib import Path
from collections import Counter
import hashlib
w=Path(sys.argv[1])
hist=set((w/'historical.txt').read_text().split());classes=Counter();bad=set();sig=hashlib.sha256()
for a,b in zip(map(json.loads,(w/'classes.jsonl').open()),map(json.loads,(w/'fields.jsonl').open()),strict=True):
 assert a['key']==b['key']
 name='nonreal' if b['kind']=='nonreal' else 'rational'
 if name=='nonreal':bad.add(a['key'])
 else:
    V=b['evidence']
    wi=0
    for k in range(2,10):
      X,Y,Z=V[k]
      for j in range(1,k):
       q,r,s=V[j]
       for i in range(j):
        a0,a1,a2=V[i];d=a0*(r*Z-s*Y)+a1*(s*X-q*Z)+a2*(q*Y-r*X)
        assert ('+' if d>0 else '-' if d<0 else '0')==a['word'][wi];wi+=1
 for label,z in [('projectives',1),('marks',a['marks']),('chambers',a['orbits'])]:classes[name+' '+label]+=z
 sig.update(f"{a['key']} {name} {a['g']} {a['marks']} {a['orbits']}\n".encode())
print(classes, 'historical matches',len(hist&bad),'new',len(bad-hist),'lost',len(hist-bad))
(w/'reference.json').write_text(json.dumps(dict(totals=classes,signedSHA=sig.hexdigest(),historic=len(hist),new=sorted(bad-hist),omitted=sorted(hist-bad)),indent=2)+'\n')
