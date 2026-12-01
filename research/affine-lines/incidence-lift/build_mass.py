"""Build exact ten-point incidence mass bounds from a hash-checked re-marking manifest."""
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import struct
import argparse

import structure

def checked(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    return data

def build(manifest, destination):
    meta = json.loads(manifest.read_text())
    root = manifest.parent.parent
    weights = Counter()
    seen = set()
    for part in meta["masks"]:
        name = part["path"]
        if name in seen:
            raise ValueError(f"Repeated mask file {name}")
        seen.add(name)
        for key, w in struct.iter_unpack("<Qq",checked(root/name,part["sha256"])):
            if w <= 0:
                raise ValueError("Nonpositive observation")
            weights[key] += w
    extra = checked(manifest.parent/meta["additional"],meta["additional_sha256"])
    for key, w in struct.iter_unpack("<Qq",extra):
        if w <= 0:
            raise ValueError("Nonpositive additional observation")
        weights[key] += w
    patterns = checked(root/"templates.txt",meta["templates_sha256"]).decode("ascii").splitlines()
    templates = [[t for ch,t in zip(pattern,structure.OLD,strict=True) if ch=="0"] for pattern in patterns]
    bins = defaultdict(Counter)
    for code, weight in weights.items():
        template, new_zeros = divmod(code, 1 << 36)
        triples = templates[template] + [t for j,t in enumerate(structure.PAIRS) if (new_zeros >> j) & 1]
        shape, orbits = structure.canon(triples)
        bins[shape][orbits[9]] += weight
    with destination.open("w",encoding="ascii",newline="\n") as out:
        for shape,observations in sorted(bins.items()):
            # Re-marking weights are scaled by 144. The orbit bit mask in the
            # canonical incidence labeling gives the exact label multiplicity.
            mass = max(Fraction(w,144*orbit.bit_count()) for orbit,w in observations.items())
            if shape == 0:
                if mass > Fraction(13991896,45): raise ValueError("Uniform mass exceeds chamber census")
                mass = Fraction(13991896,45)
            print(format(shape,"x"),mass.numerator,mass.denominator,file=out)
    print(json.dumps({"maskParents":meta["mask_parents"],"patterns":len(weights),"shapes":len(bins),
                      "manifestSha256":hashlib.sha256(manifest.read_bytes()).hexdigest(),
                      "tableSha256":hashlib.sha256(destination.read_bytes()).hexdigest()}))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path);p.add_argument("output_table",type=Path)
    args=p.parse_args();build(args.manifest,args.output_table)
