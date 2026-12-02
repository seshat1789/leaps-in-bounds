"""Verify quadratic models for all 64 non-Perles weight-eleven irrational types."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

def main():
    here = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fields', required=True, type=Path, help='Published weight-eleven-fields directory')
    p.add_argument('--pencil', required=True, type=Path, help='ten-point-order-types/pencil.cjs')
    a = p.parse_args()
    sys.path.insert(0,str(a.fields.resolve()))
    spec = importlib.util.spec_from_file_location('checked_fields_replay', a.fields/'replay.py')
    checked = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checked)
    valid_shapes = checked.all_shapes()
    with gzip.open(a.fields/'algebraic.jsonl.gz','rt') as f:
        original = {r['key']:r for r in map(json.loads,f)}
    with (here/'quadratic-witnesses.jsonl').open() as f:
        overlay = {r['key']:r for r in map(json.loads,f)}
    assert len(original) == 64 and len(overlay) == 17
    assert set(overlay) == {key for key, r in original.items() if len(r['minimum'])>3}
    for key, new in overlay.items():
        assert new['shape']==original[key]['shape']
    original.update(overlay)
    with TemporaryDirectory() as temp:
        table = Path(temp)/'signed-words.jsonl'
        with table.open('w',encoding='utf-8',newline='\n') as out:
            for key, row in original.items():
                assert len(row['minimum'])==3
                word = checked.algebraic(row, valid_shapes)
                out.write(json.dumps({'key':key,'word':word})+'\n')
        subprocess.run(['node',here/'verify_keys.cjs',a.pencil.resolve(),table],check=True)
    print('Verified 64 distinct signed quadratic witnesses, including all 17 replacements.')

if __name__=='__main__':
    main()
