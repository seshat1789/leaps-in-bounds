"""Read the original FMM archive, dualize its chirotopes, and run the census."""
import argparse
import hashlib
from itertools import combinations
from pathlib import Path
import subprocess
from zipfile import ZipFile

SOURCE_SHA256 = "a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7"


def dual(source):
    """For I in colex order, chi*(I) = sign(I,I-complement) chi(I-complement)."""
    labels = range(9)
    bases = sorted(combinations(labels, 6), key=lambda t: t[::-1])
    triples = sorted(combinations(labels, 3), key=lambda t: t[::-1])
    values = dict(zip(bases, source, strict=True))
    signs = []
    for triple in triples:
        complement = tuple(i for i in labels if i not in triple)
        value = values[complement]
        if (sum(triple) - 3) % 2:
            value = {"+": "-", "-": "+", "0": "0"}[value]
        signs.append(value)
    return "".join(signs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="FMM n_n9r6.zip")
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Source archive SHA-256 mismatch")
    with ZipFile(args.archive) as archive:
        rows = archive.read("n_n9r6.txt").decode("ascii").splitlines()
    if len(set(rows)) != 274 or len(rows) != 274:
        raise ValueError("Expected 274 distinct rank-six source rows")
    if any(len(row) != 84 or set(row) - set("+-0") for row in rows):
        raise ValueError("Invalid source sign word")
    parents = "\n".join(map(dual, rows)) + "\n"
    driver = Path(__file__).with_name("census.cjs")
    subprocess.run(["node", str(driver)], input=parents.encode("ascii"), check=True)


if __name__ == "__main__":
    main()
