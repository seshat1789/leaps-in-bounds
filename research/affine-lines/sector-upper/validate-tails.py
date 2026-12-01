from pathlib import Path
import json
p=Path(__file__).parent
sample=json.loads((p/'independent-check.json').read_text(encoding="utf-8-sig"))
for i,e,s,hist in sample['sample_rows']:
    assert hist[7]<=18*e and sum(hist[6:])<=102*e
    n=e*(e-1)
    left=210*s
    w7=min(210*min(n,18*e),left//7);left-=7*w7
    w6=min(210*min(n,102*e)-w7,left//6);left-=6*w6
    w5=left//5
    support=[(0,210*n-w5-w6-w7),(5,w5),(6,w6),(7,w7)]
    for k in range(3):
        for d in range(1,4):
            assert sum(w*(1+2*k+2*u)**d for u,w in support)>=210*sum(c*(1+2*k+2*u)**d for u,c in enumerate(hist))
print("Explicit pair moments obey all 54 tested inequalities.")
