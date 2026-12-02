"""Compare the small-field embeddings with the characteristic-only exceptional catalogue."""
import hashlib,itertools,json,lzma
from pathlib import Path
import argparse
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('small',type=Path);p.add_argument('characteristics',type=Path)
a=p.parse_args()
raw=a.characteristics.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='d46cbbf429ac3c30d2434b0111c158ce9ad41a4abf8f22be310a634239bc2b3b'
exception={r['index']:r for r in json.loads(lzma.decompress(raw))}
out={}
for row in json.loads(a.small.read_text()):
    q=row['order'];char=2 if q==4 else q
    overlap=sorted(r['index'] for r in row['records'] if r['index'] in exception)
    assert all(exception[i].get('witness',{}).get('p')==char for i in overlap)
    target=sorted(i for i,r in exception.items() if r.get('witness',{}).get('p')==char and len(r['witness']['mod'])-1==(2 if q==4 else 1))
    assert set(target)<=set(overlap)
    out[q]=dict(total=row['matroids'],characteristic_only_indices=overlap)
print(json.dumps(out,indent=2))
