"""Pair original and independently constructed rational nine-point realizations."""

import hashlib
import runpy
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from emit_rational_eight_line_charts import integer_columns, determinant

TRIPLES = [(i,j,k) for k in range(2,9) for j in range(1,k) for i in range(j)]
REVERSE = bytes.maketrans(b'+-',b'-+')
PERLES = 456115
GENERATOR_SHA = 'f494da4742b13c8d5c4a0eceaae3caf21645d9cfd6d15780e20862c54ab865bb'
MATRIX_SHA = 'da69eaf8a6d583e0d2872591864fdc7cd755e76f9866061d2a3b5094fc4a4289'


def signed(points):
    values = (determinant(points[i],points[j],points[k]) for i,j,k in TRIPLES)
    return bytes(43 if value>0 else 45 if value<0 else 48 for value in values)


def encode(points):
    return ' '.join(str(x) for p in points for x in p).encode('ascii')


def check_hash(path, expected):
    with path.open('rb') as stream:
        actual = hashlib.file_digest(stream, 'sha256').hexdigest()
    if actual != expected:
        raise ValueError(f'Unexpected SHA-256 for {path}: {actual}')


def pair(parents, matrices, generator, output):
    check_hash(generator, GENERATOR_SHA)
    check_hash(matrices, MATRIX_SHA)
    rows = parents.read_bytes().splitlines()
    index = {s:i for i,s in enumerate(rows) if i!=PERLES}
    if len(index)!=460778 or len(rows)!=460779:
        raise ValueError('The complete FMM realizable sign catalogue is required')
    independent = {}
    for points in runpy.run_path(str(generator))['arrangements']():
        s = signed(points)
        if s not in index:
            s = s[:56] + s[56:].translate(REVERSE)
            points = points[:8] + [tuple(-v for v in points[8])]
            if signed(points)!=s:
                raise ValueError('Column orientation mismatch')
        i = index[s]
        if i in independent:
            raise ValueError(f'Duplicate generated type {i}')
        independent[i] = encode(points)
    if len(independent)!=len(index):
        raise ValueError('Independent realizations are incomplete')
    paired = [None] * len(rows)
    perles = 0
    with ZipFile(matrices) as archive:
        for member in archive.namelist():
            with archive.open(member) as stream:
                for header in stream:
                    if not header.strip():
                        continue
                    s = next(stream).strip()
                    coordinates = [next(stream) for _ in range(3)]
                    if s==rows[PERLES]:
                        if header.strip()!=b'NO:456390' or not any(b'sqrt' in p for p in coordinates):
                            raise ValueError('Unexpected irrational record')
                        perles += 1
                        continue
                    i = index[s]
                    points = integer_columns(coordinates)
                    if signed(points)!=s or paired[i] is not None:
                        raise ValueError(f'Invalid source realization at row {i}')
                    paired[i] = b' '.join((str(i).encode(),encode(points),independent.pop(i)))+b'\n'
    if independent or perles!=1:
        raise ValueError('Matrix and sign catalogues disagree')
    with output.open('wb') as stream:
        stream.writelines(row for row in paired if row is not None)
