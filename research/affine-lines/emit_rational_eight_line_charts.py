"""Emit eight-line integer arrangements from the original FMM matrix archive.

With Python 3.11 or later, supply your local realization93_mat.zip. Each rational projective matrix
contributes nine marked charts. The all-parallel arrangement contributes the
single nonessential type. Symmetric markings can produce equivalent rows.
Use --digest-only to run without writing the large output file, or
--output PATH to write LF-terminated ASCII rows (--output - for stdout).

Source: K. Fukuda, H. Miyata and S. Moriyama, Complete Enumeration of Small
Realizable Oriented Matroids, https://arxiv.org/abs/1204.0645 .
"""
import argparse
from contextlib import nullcontext
import hashlib
import json
from math import gcd, lcm
from pathlib import Path
import re
import sys
import zipfile

ARCHIVE_SHA256 = "da69eaf8a6d583e0d2872591864fdc7cd755e76f9866061d2a3b5094fc4a4289"
PERLES_ID = 456390
MEMBER = re.compile(r"realization93_mat/realization93_(\d+)_(\d+)_mat\.txt")
TRIPLES = [(a, b, c) for c in range(2, 9) for b in range(1, c) for a in range(b)]


def integer_columns(matrix_rows):
    """Clear denominators independently in each labeled homogeneous column."""
    columns = [[] for _ in range(9)]
    for i, row in enumerate(matrix_rows, 1):
        fields = row.split(b", ")
        if len(fields) != 9:
            raise ValueError(f"Expected nine entries in matrix row {i}")
        for j, field in enumerate(fields, 1):
            label, value = field.split(b"=")
            if label != f"v{i}{j}".encode():
                raise ValueError(f"Unexpected matrix label {label!r}")
            numerator, denominator = map(int, value.split(b"/"))
            if denominator <= 0:
                raise ValueError("Expected a positive rational denominator")
            columns[j - 1].append((numerator, denominator))
    points = []
    for column in columns:
        scale = lcm(*(den for _, den in column))
        integers = [num * (scale // den) for num, den in column]
        common = gcd(*integers)
        if not common:
            raise ValueError("Zero homogeneous column")
        points.append(tuple(v // common for v in integers))
    return points


def determinant(u, v, w):
    a, b, c = u
    d, e, f = v
    g, h, i = w
    return a * (e*i - f*h) - b * (d*i - f*g) + c * (d*h - e*g)


def matrices(archive):
    """Read catalog IDs in numeric order and check the archived chirotopes."""
    members = []
    for name in archive.namelist():
        match = MEMBER.fullmatch(name)
        if not match:
            raise ValueError(f"Unexpected archive member {name!r}")
        members.append((*map(int, match.groups()), name))
    previous = 0
    rational = irrational = 0
    for low, high, name in sorted(members):
        with archive.open(name) as member:
            lines = (line.strip() for line in member if line.strip())
            for header in lines:
                if not header.startswith(b"NO:"):
                    raise ValueError(f"Expected a catalog ID in {name}")
                index = int(header[3:])
                if not low <= index <= high or index <= previous:
                    raise ValueError(f"Out-of-order catalog ID {index}")
                previous = index
                signs = next(lines)
                if len(signs) != 84 or not set(signs) <= set(b"+-0"):
                    raise ValueError(f"Invalid chirotope header for catalog ID {index}")
                raw = [next(lines) for _ in range(3)]
                if index == PERLES_ID:
                    if not any(b"\\sqrt{5}" in row for row in raw):
                        raise ValueError("Unexpected Perles record")
                    irrational += 1
                    continue
                points = integer_columns(raw)
                actual = bytearray()
                for a, b, c in TRIPLES:
                    value = determinant(points[a], points[b], points[c])
                    actual.append(43 if value > 0 else 45 if value < 0 else 48)
                if actual != signs:
                    raise ValueError(f"Chirotope mismatch for catalog ID {index}")
                rational += 1
                yield index, points
    if (rational, irrational) != (460778, 1):
        raise ValueError(f"Unexpected source counts: {rational} rational, {irrational} irrational")


def affine_row(points, mark):
    """Use the marked linear form as homogeneous Z and set Z=1."""
    normal = points[mark]
    k = next(i for i, value in enumerate(normal) if value)
    i, j = (t for t in range(3) if t != k)
    entries = []
    for h, line in enumerate(points):
        if h == mark:
            continue
        a = line[i] * normal[k] - line[k] * normal[i]
        b = line[j] * normal[k] - line[k] * normal[j]
        c = -line[k]                  # a X + b Y = c
        if not (a or b):
            raise ValueError("A second line coincides with the marked line")
        factor = gcd(a, b, c)
        if (a or b) < 0:
            factor = -factor
        entries.extend((str(a // factor), str(b // factor), str(c // factor)))
    return (" ".join(entries) + "\n").encode("ascii")


def emit(path, output):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != ARCHIVE_SHA256:
            raise ValueError("The SHA-256 does not match the original realization93_mat.zip")
    digest = hashlib.sha256()
    rows = byte_count = 0
    def write(row):
        nonlocal rows, byte_count
        digest.update(row)
        if output is not None:
            output.write(row)
        rows += 1
        byte_count += len(row)

    with zipfile.ZipFile(path) as archive:
        for _, points in matrices(archive):
            for mark in range(9):
                write(affine_row(points, mark))
    write((" ".join(f"1 0 {i}" for i in range(8)) + "\n").encode("ascii"))
    if rows != 4147003:
        raise ValueError(f"Unexpected row count {rows}")
    return dict(rational_matrices=460778, skipped_perles_id=PERLES_ID,
                affine_rows=rows, output_bytes=byte_count, output_sha256=digest.hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--digest-only", action="store_true")
    action.add_argument("--output", help="Output path, or - for stdout")
    args = parser.parse_args()
    if args.digest_only:
        destination = nullcontext(None)
    elif args.output == "-":
        destination = nullcontext(sys.stdout.buffer)
    else:
        destination = open(args.output, "xb")
    with destination as output:
        print(json.dumps(emit(args.archive, output), sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
