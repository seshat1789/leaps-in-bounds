"""Reproduce the projected uniform obstructions in all 14 four-triple incidence shapes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from shapes import shapes

HERE=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--seeds',type=Path,required=True)
    p.add_argument('--proof-code',type=Path,default=HERE.parent/'star-obstructions')
    p.add_argument('--canonical',type=Path,default=HERE.parent/'long-flat/canonical.cjs')
    a=p.parse_args()
    cache=a.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    # This companion checks every seed polynomial and generates required/strict bracket lists.
    subprocess.run(['python',HERE.parent/'three-triple-obstructions/three_obstructions.py','--cache',cache/'seeds',
                    '--seeds',a.seeds.resolve(),'--proof-code',a.proof_code.resolve(),'--canonical',a.canonical.resolve()],check=True)
    shape_file=cache/'shapes.json'
    shape_file.write_text(json.dumps(shapes(),indent=2)+'\n')
    subprocess.run(['node',HERE/'project.cjs',a.canonical.resolve(),cache/'seeds/seeds.txt',cache/'seeds/strict.json',
                    shape_file,cache/'projected'],check=True)
    report=cache/'projected/reference.json'
    if json.loads(report.read_text())!=json.loads((HERE/'reference.json').read_text()):
        raise ValueError('Different projected class counts')
    pins=json.loads((HERE/'streams.json').read_text())
    for k,target in pins.items():
        if hashlib.sha256((cache/'projected'/(k+'.jsonl')).read_bytes()).hexdigest()!=target:
            raise ValueError('Canonical projection mismatch: '+k)
    print('All 14 full signed obstruction streams match their reference digests.')

if __name__=='__main__':main()
