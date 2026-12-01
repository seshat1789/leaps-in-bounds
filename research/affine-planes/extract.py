"""Extract one published acyclic representative of each real projective class."""
import hashlib
import lzma
from pathlib import Path
import sys
from zipfile import ZipFile


def extract(archive_path, destination):
    with archive_path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != "a10d206fad550912ca937f151bee2df22cb064c708aaa3e368d88de7ddfae5ce":
        raise ValueError("The ZIP differs from the archived FMM order_type84.zip")
    indices = Path(__file__).with_name("representative-rows.txt.xz")
    with lzma.open(indices, "rt", encoding="ascii") as stream:
        rows = [int(line) for line in stream]
    if len(rows) != 177504 or rows != sorted(set(rows)) or rows[0] < 1:
        raise ValueError("Invalid one-based representative row indices")

    selected = 0
    with ZipFile(archive_path) as archive, destination.open("wb") as target:
        with archive.open("order_type84.txt") as source:
            for i, line in enumerate(source, 1):
                if selected < len(rows) and i == rows[selected]:
                    signs = line.strip()
                    if len(signs) != 70 or set(signs) - set(b"+-0"):
                        raise ValueError(f"Bad chirotope at input row {i}")
                    target.write(signs + b"\n")
                    selected += 1
    if i != 10559305 or selected != len(rows):
        raise ValueError("Incomplete input")
    print(f"Extracted {selected:,} representatives from {i:,} published records")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python extract.py order_type84.zip representatives.txt")
    extract(Path(sys.argv[1]), Path(sys.argv[2]))
