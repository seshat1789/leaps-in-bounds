"""Reproduce the ten-point specialization classification using the upstream data."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('uniform_certificates',type=Path)
    p.add_argument('negative_nine_archive',type=Path)
    p.add_argument('--minor-package',type=Path,default=HERE.parent/'forbidden-deletions')
    p.add_argument('--words-output',type=Path,help='Save one signed representative and marking count per proven nonrealizable class')
    args=p.parse_args()
    from verify_seeds import EXPECTED
    if hashlib.sha256(args.uniform_certificates.read_bytes()).hexdigest()!=EXPECTED:
        raise ValueError('Different uniform input')
    spec=importlib.util.spec_from_file_location('forbidden_nine',args.minor_package/'replay.py')
    negative=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(negative)
    if hashlib.sha256(args.negative_nine_archive.read_bytes()).hexdigest()!=negative.SOURCE_SHA256:
        raise ValueError('Different nonuniform input')
    subprocess.run([sys.executable,HERE/'verify_witnesses.py'],check=True)
    with tempfile.TemporaryDirectory() as work:
        work=Path(work)
        with ZipFile(args.negative_nine_archive) as z:
            data=z.read('n_n9r6.txt').decode('ascii').splitlines()
        (work/'negative.txt').write_bytes(('\n'.join(map(negative.dual,data))+'\n').encode())
        subprocess.run([sys.executable,HERE/'flats.py',args.uniform_certificates,work/'flats.json'],check=True)
        result=work/'counts.json'
        subprocess.run(['node',HERE/'multiflat.cjs',args.minor_package,work/'negative.txt',
                        work/'flats.json',HERE/'witnesses.jsonl',result,*([work/'nonreal.txt'] if args.words_output else [])],check=True)
        actual=json.loads(result.read_text())
        if actual!=json.loads((HERE/'reference.json').read_text()):
            raise ValueError('Recomputed counts differ from the reference')
        if args.words_output:
            copyfile(work/'nonreal.txt',args.words_output)
    print('All checks passed for',actual['nonuniformClasses'],'proper specializations.')


if __name__=='__main__':main()
