"""Replay the official affine-line family checker on the saved nine-line output."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import types

FAMILY = '7f83eec25ca561d37d77627a0cefebfde10531e6df379f1d8e28be09297bff9c'
WITNESS = 'd5e55545be0c35a2ca648f4211aac6912e043d1eee39181b7dcc8f9a47976408'
KEYS = '33da1a12ebc37aee0f850890a39098dce01de6455c2982ceb5655c15c0337e8c'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('upstream',type=Path,help='Leaps in Bounds source directory')
    p.add_argument('witness',type=Path,help='LF-terminated generator stdout')
    args = p.parse_args()
    scripts = args.upstream.resolve()/'scripts'
    sys.path.insert(0,str(scripts))
    for package in ('certificates','certificates.families'):
        module = types.ModuleType(package)
        module.__path__ = [str(scripts.joinpath(*package.split('.')))]
        sys.modules[package]=module
    from certificates.families import line_arrangement as family
    if hashlib.sha256(Path(family.__file__).read_bytes()).hexdigest()!=FAMILY:
        raise ValueError('Different family checker')
    seen = hashlib.sha256()
    key_stream = hashlib.sha256()

    class Lines:
        def lines(self):
            with args.witness.open('rb') as stream:
                for row in stream:
                    if not row.endswith(b'\n') or b'\r' in row:
                        raise ValueError('Expected LF-terminated ASCII rows')
                    seen.update(row)
                    yield row.decode('ascii')
            if seen.hexdigest()!=WITNESS:
                raise ValueError('Different generator output')

    upstream_count=family.count_distinct
    counts=[]
    def observe(batches):
        for batch in batches:
            key_stream.update(batch)
            yield batch
    def count(batches):
        result=upstream_count(observe(batches))
        counts.extend(result)
        return result
    family.count_distinct=count
    try:
        family.line_arrangement_check_witness({'n':9},'lower',8176554,
            {'witness':{'format':'lines','generated':Lines()}})
    finally:
        family.count_distinct=upstream_count
    if counts!=[8253067,8176554] or key_stream.hexdigest()!=KEYS:
        raise ValueError('Different canonical forms or row count')
    print(json.dumps(dict(rows=counts[0],distinct=counts[1],output_sha256=seen.hexdigest(),
                          key_sha256=key_stream.hexdigest())))


if __name__=='__main__':
    main()
