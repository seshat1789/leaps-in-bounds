"""Compare independent marked deletion targets with the main signed-class catalogue."""
from pathlib import Path
from fractions import Fraction
import json,sys,hashlib
census,control=map(Path,sys.argv[1:]);a=json.loads(census.read_text());b=json.loads(control.read_text())['details']
assert set(a)==set(b)-{'four-collinear'}
raw=marks=uniques=0
for k,r in a.items():
    z=r['abstract'];v=b[k]
    assert z['marks']==v['marked'] and Fraction(z['mass'])==Fraction(v['mass'])
    if v['projective'] is not None:assert z['classes']==v['projective'];uniques+=1
    marks+=z['marks'];raw+=z['classes']
print(json.dumps(dict(shapes=len(a),projective=raw,markings=marks,independent_projective_controls=uniques,main_sha256=hashlib.sha256(census.read_bytes()).hexdigest(),control_sha256=hashlib.sha256(control.read_bytes()).hexdigest())))
