"""Replay the catalogue, group and field totals using the original MMIB input files."""
import argparse,hashlib,json,lzma,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for name in ['mmib','fields','characteristics','output']:p.add_argument(name,type=Path)
a=p.parse_args();here=Path(__file__).resolve().parent;base=a.mmib.resolve();out=a.output.resolve()
pins=json.loads((here/'pins.json').read_text())
def sha(x):return hashlib.sha256(x).hexdigest()
def text_digest(path):return sha(('\n'.join(path.read_text().splitlines())+'\n').encode())
for name,h in pins.items():
 if name in ['r03n10.txt.xz','ten-rows.tsv']:continue
 path={'fields':a.fields,'characteristics':a.characteristics}.get(name,base/name)
 assert text_digest(path)==h,(name,path)
cat=base/'r03n10.txt.xz';assert sha(cat.read_bytes())==pins[cat.name]
subprocess.run([sys.executable,str(here/'classify.py'),str(cat),str(a.fields.resolve()),str(a.characteristics.resolve()),str(out),'--small',str(base)],check=True)
rows=(out/'ten-rows.tsv').read_bytes()
assert sha(rows)==pins['ten-rows.tsv'] and rows==lzma.decompress((here/'ten-rows.tsv.xz').read_bytes())
assert json.loads((out/'counts.json').read_text())==json.loads((here/'counts.json').read_text())
print('All 10,037 row identities and all size/field totals verified.')
