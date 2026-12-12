"""Verify the peak and the strict bound on the complementary halfspace."""
from fractions import Fraction
import gzip
import json
from pathlib import Path
import sys

from mixed_system import original, prepare
from peak import peak_rows


def verify(path):
    matrix, rhs = prepare(path)
    row, bound = peak_rows(original(path))
    matrix.append(row)
    rhs.append(bound)
    scale = 1 << 34
    with gzip.open(Path(__file__).with_name("mixed-peak-746460.json.gz"), "rt") as source:
        tree = json.load(source)
    boxes = [([0]*9 + [-scale]*2, [scale//2]*8 + [scale]*3)]
    largest = 0
    leaves = 0
    for node in tree:
        lower, upper = boxes.pop()
        if type(node) is int:
            assert 0 <= node < 11
            midpoint = (lower[node]+upper[node]) // 2
            assert lower[node] < midpoint < upper[node]
            left_upper, right_lower = upper.copy(), lower.copy()
            left_upper[node] = right_lower[node] = midpoint
            boxes.extend([(right_lower,upper), (lower,left_upper)])
            continue
        leaves += 1
        residual = [a+b for a,b in zip(lower,upper)]
        score = -sum(a*b for a,b in zip(lower,upper))
        for i, weight in node:
            assert type(i) is int and 0 <= i < len(matrix)
            assert type(weight) is int and weight > 0
            score += weight * scale * rhs[i]
            for j, entry in enumerate(matrix[i]):
                residual[j] -= weight * entry
        score += sum(max(c*a,c*b) for c,a,b in zip(residual,lower,upper))
        largest = max(largest,score)
    assert not boxes and len(tree) == 2*leaves-1
    cap = Fraction(746460,1000000)
    result = Fraction(largest,scale**2)
    assert result < cap < Fraction(11,8)
    assert (Fraction(11,8)-cap)**2 > Fraction(32,81)
    print(f"{leaves} leaves, largest strict upper bound {result}, peak contacts 27")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions for certificate checks")
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"station.npz")
