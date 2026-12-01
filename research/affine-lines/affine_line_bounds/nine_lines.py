"""Reproduce the bounds for nine unrestricted affine lines. Python 3.10+ and Node.js."""
import argparse
from array import array
from functools import cache
from hashlib import sha256
from itertools import combinations
from math import comb, perm
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from count_secant_cells import build_scores

HERE = Path(__file__).resolve().parent
POSITIVE = "297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139"
NEGATIVE = "a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7"
MATRICES = "da69eaf8a6d583e0d2872591864fdc7cd755e76f9866061d2a3b5094fc4a4289"
ORDERS = "2ca4cae2a4682076cb54eac9e797702b470e1a940129e99c27f8895610afb700"
SCORE_HASHES = {
    "generic.u16": "8bf5482fc3278b947aad685a471e26000d2763ed5ec8c0b8ae2b517e55147f57",
    "union.u16": "f66f40f38459e263f9d7a095e5bf5e4d9da1fb18b93c09b429607531f83b497a",
    "vertices.u16": "b59c9d314686d05490c5b6bc970a6ea2654dff53ef2a28a4b119222353e1fd5e",
}
BITS = [1 << i for i in range(9)]
PAIRS = [a | b for a, b in combinations(BITS, 2)]
TRIPLES = [m for m in range(512) if m.bit_count() == 3]
ZERO_PATTERN = bytes.maketrans(b"+-", b"++")


def check_file(path, expected):
    digest = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise ValueError(f"Unexpected SHA-256 for {path}: {digest.hexdigest()}")


def unpack(path):
    with ZipFile(path) as archive:
        member, = archive.namelist()
        return archive.read(member)


def dual(row):
    # Complements are in reverse colex order. Apply the parity of the
    # concatenation of the sorted triple and its sorted complement.
    result = bytearray()
    for mask, sign in zip(TRIPLES, reversed(row)):
        indices = [i for i in range(9) if mask & (1 << i)]
        if (sum(indices) - 3) % 2:
            sign = {43: 45, 45: 43, 48: 48}[sign]
        result.append(sign)
    return bytes(result)


def ceiling(score, order):
    return (score + order - 1) // order


@cache
def abstract_score(pattern):
    """Separate every external secant crossing into ordinary pair crossings."""
    zeros = {mask for mask, sign in zip(TRIPLES, pattern) if sign == 48}
    joins = {pair | sum(bit for bit in BITS if not bit & pair and pair | bit in zeros)
             for pair in PAIRS}
    degrees = [sum(bool(line & bit) for line in joins) for bit in BITS]
    external = comb(len(joins), 2) - sum(comb(d, 2) for d in degrees)
    return 2 * (sum(degrees) + 2 * external) - 8

def uint16(path):
    data = array("H")
    data.frombytes(path.read_bytes())
    if sys.byteorder != "little":
        data.byteswap()
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("positive", "negative", "matrices", "cache"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    for path, digest in [(args.positive, POSITIVE), (args.negative, NEGATIVE),
                         (args.matrices, MATRICES)]:
        check_file(path, digest)
    args.cache.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        positive = tmp / "positive.txt"
        positive.write_bytes(unpack(args.positive))
        orders = args.cache / "positive-orders.u16"
        scores = [args.cache / name for name in SCORE_HASHES]
        if not orders.exists():
            subprocess.run(["node", HERE / "group_orders.cjs", positive, orders], check=True)
        check_file(orders, ORDERS)
        if not all(path.exists() for path in scores):
            build_scores(args.matrices, positive, scores)
        for path in scores:
            check_file(path, SCORE_HASHES[path.name])
        negative = [dual(row) for row in unpack(args.negative).splitlines()]
        negfile = tmp / "negative.txt"
        negfile.write_bytes(b"\n".join(negative))
        negorders = tmp / "negative-orders.u16"
        subprocess.run(["node", HERE / "group_orders.cjs", negfile, negorders], check=True)
        excluded = 0
        for row, order in zip(negative, uint16(negorders), strict=True):
            abstract = abstract_score(row.translate(ZERO_PATTERN))
            # For a uniform parent omit the 442 open chambers (uniform children).
            excluded += ceiling(abstract - (442 if b"0" not in row else 0), order)

        general_lower = [3_111_341, 458_563_912, 45_438_888_365, 6_081_237_892_789]
        sums = [0] * 4
        near_pencils = 0
        data = zip(positive.read_bytes().splitlines(), uint16(orders),
                   *(uint16(path) for path in scores), strict=True)
        for row, order, generic, union, vertices in data:
            if generic == 0:
                near_pencils += 1
                continue
            uniform = b"0" not in row
            sums[0] += ceiling(union - (442 if uniform else 0), order)
            for r in range(2, 5):
                # Ordered placements may repeat any positive-dimensional stratum.
                ways = sum(comb(r, j) * perm(vertices, j) * (generic - vertices)**(r-j)
                           for j in range(r+1))
                if uniform:
                    ways -= 442**r
                sums[r-1] += ceiling(ways, order)
    lower = [ceiling(total, perm(n, n-9)) + gp + (5 if n == 9 else 1)
             for n, (total, gp) in enumerate(zip(sums, general_lower), 9)]
    upper9 = 1 + 10 * (95_052_532 - 312_356) + general_lower[0] - excluded - 8
    gp_upper = [458_563_912, 123_676_449_000, 60_283_836_380_304]
    upper = [upper9] + [g * sum(comb(t, j) for j in range(h+1))
                        for g, t, h in zip(gp_upper, [32, 40, 47], [16, 20, 24])]
    print(f"Near-pencils {near_pencils}; nonuniform unrealizable exclusions {excluded:,}")
    for n, (lo, hi) in enumerate(zip(lower, upper), 9):
        print(f"{n} affine lines: {lo:,} to {hi:,}")
    if (near_pencils, excluded, upper9) != (1, 211163, 950301931) or lower != [
        465102958, 49583779910, 5016922446176, 485902308990568
    ]:
        raise ValueError("Unexpected census totals")


if __name__ == "__main__":
    main()
