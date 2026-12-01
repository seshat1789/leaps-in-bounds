"""Recompute exact connected long-flat reciprocal masses from the complete signed catalogue."""
import hashlib,sys,tempfile,subprocess
from collections import Counter
from fractions import Fraction
from pathlib import Path
from structure import canon
EXPECTED='97fc531774a4c963daa99420c258d48c9ddd3da69b3e620f79bdf591947b3a8f'
CANONICAL='c9e7f3363c55ad05cdebed824d156ce3cf95ea7331123c80cec4b64ef485b634'
HERE=Path(__file__).parent
def run(canonical,classes):
    if hashlib.sha256(classes.read_bytes()).hexdigest()!=EXPECTED:raise ValueError('different catalogue')
    if hashlib.sha256(canonical.read_bytes()).hexdigest()!=CANONICAL:raise ValueError('different canonical function')
    triples=[(a,b,c) for c in range(10) for b in range(c) for a in range(b)]
    patterns=Counter();masses=Counter()
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'patterns.txt'
        subprocess.run(['node',HERE/'long.cjs',canonical,classes,path],check=True)
        for row in path.read_text().splitlines():
            pattern,g,n=row.split();patterns[pattern]+=Fraction(int(n),int(g))
    for pattern,value in patterns.items():
        key=canon(t for t,x in zip(triples,pattern) if x=='0')[0]
        if key!=int('fffffffffffffffffffff000000000',16):masses[key]+=value
    data=''.join(f'{key:x} {v.numerator} {v.denominator}\n' for key,v in sorted(masses.items())).encode()
    if data!=(HERE/'long-masses.tsv').read_bytes():raise ValueError('reciprocal mass mismatch')
    print(len(masses),'connected incidence shapes checked')
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
