"""Run the field classification in this writable copy and verify LF-normalized input/output hashes."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
import sympy
w=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--shapes',type=Path);p.add_argument('--abstract',type=Path)
a=p.parse_args()
def source(explicit,sibling,local):
 if explicit:return explicit
 return sibling if sibling.exists() else local
shapes=source(a.shapes,w.parent/'inputs/shape-hex.txt',w/'inputs/shape-hex.txt')
abstract=source(a.abstract,w.parent/'abstract/classes.jsonl',w/'inputs/classes.jsonl')
pins=json.loads((w/'checksums.json').read_text())
assert sympy.__version__=='1.14.0' and sha(shapes)==pins['inputs/shape-hex.txt'] and sha(abstract)==pins['inputs/classes.jsonl']
for command in ([sys.executable,'-B',w/'solve.py',shapes],[sys.executable,'-B',w/'special_result.py'],['node',w/'classify-all.cjs',abstract]):
 subprocess.run(command,check=True)
for f,h in pins.items():
 if not f.startswith('inputs/'):assert sha(w/f)==h,f
print('Verified all five output hashes.')
