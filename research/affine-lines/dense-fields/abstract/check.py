"""Check normalized streams against a frozen complete signed catalogue and its disjoint partition."""
import hashlib,json,sys
from pathlib import Path
here=Path(__file__).parent
def read_rows(path):return [json.loads(s) for s in path.read_text().splitlines()]
def digest(rows):
    # Signed pencil canonical keys fix projective isomorphism classes.
    data=''.join(f"{r['key']} {r['g']} {r['marks']} {r['F']} {r['orbits']}\n" for r in sorted(rows,key=lambda r:r['key']))
    return hashlib.sha256(data.encode('ascii')).hexdigest()
def stats(rows):
    assert len({r['key'] for r in rows})==len(rows)
    return dict(classes=len(rows),markings=sum(r['marks'] for r in rows),chamberOrbits=sum(r['orbits'] for r in rows),sha256=digest(rows))
def report(base):
    all_rows=read_rows(base/'classes.jsonl')
    groups=json.loads((base/'joins.json').read_text())['categories']
    assert set(groups)=={'solver','historic'}
    partition=groups['solver']+groups['historic']
    assert stats(partition)==stats(all_rows)
    return dict(abstract=stats(all_rows),real=stats(groups['solver']),nonreal=stats(groups['historic']))
if __name__=='__main__':
    expected=json.loads((here/'reference.json').read_text())
    actual=report(here)
    if actual!=expected:raise ValueError(actual)
    print(json.dumps(actual,indent=2))
