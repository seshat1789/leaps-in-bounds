"""Reproduce the 841 exact packed rows and their CPU-sized proof batches."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import argparse

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('coordinates', nargs='?', type=Path, default=root.parent / 'audit/gram841_coordinates.txt')
parser.add_argument('output', nargs='?', type=Path, default=root / 'LeapsInBounds/Proofs/K12')
args = parser.parse_args()
raw = args.coordinates.read_bytes()
assert sha256(raw).hexdigest() == '995264fe8be616cc546f04ef542dbf4ef6effe9ba5dfa4ceec1aa7e069f476a9'
rows = [[round(Fraction(entry)*10**8) for entry in line.split()] for line in raw.decode('ascii').splitlines() if line.strip()]
assert len(rows) == 841 and all(len(r) == 12 for r in rows)
base, shift, bound = 2**64, 10**8, 99999995**2
target = args.output
target.mkdir(parents=True, exist_ok=True)

def pack(values):
    return sum(x*base**i for i,x in enumerate(values))

packed = []
for r in rows:
    shifted = [x+shift for x in r]
    assert all(0 <= x <= 2*shift for x in shifted)
    triple = pack(shifted), pack(reversed(shifted)), 2*shift*sum(shifted)
    assert all(triple[0]//base**i%base - shift == r[i] for i in range(12))
    packed.append(triple)

norms = [sum(x*x for x in r) for r in rows]
maximum = max(sum(a*b for a,b in zip(r,s)) for i,r in enumerate(rows) for s in rows[:i])
assert 2*maximum <= bound <= min(norms)

chunks = []
start = 0
while start < len(rows):
    stop, pairs = start, 0
    while stop < len(rows) and pairs+len(rows)-stop-1 <= 12000:
        pairs += len(rows)-stop-1
        stop += 1
    assert stop > start
    chunks.append((start,stop,pairs))
    start = stop

def write_module(name, imports, lines):
    public = 'module\n\n' + ''.join('public import '+m+'\n' for m in imports)
    content = public + '\n@[expose] public section\n\nnamespace LeapsInBounds.KissingNumber.FixedRows\n\nopen PackedKissing\n\n'
    (target / (name+'.lean')).write_bytes((content+'\n'.join(lines)+'\n\nend LeapsInBounds.KissingNumber.FixedRows\n').encode('utf-8'))

data = ['/- Integer directions obtained by reading the decimal coordinates of Takhanov,',
        'Assylbekov and Yun exactly, scaling by 10^8 and rounding to nearest, ties to even.',
        'Rows store the two base-2^64 encodings of the shifted coordinates and twice the',
        'shift times their sum. The soundness proof checks the relation between all three. -/']
for i, (start,stop,_) in enumerate(chunks):
    data += [f'def group{i} : List Row := [']
    for j in range(start,stop):
        fw,rv,w = packed[j]
        data.append(f'  ⟨{fw:#x}, {rv:#x}, {w}⟩'+(',' if j+1 < stop else ']'))
    data.append('')
N = len(chunks)
data.append(f'def tail{N} : List Row := []')
for i in reversed(range(N)):
    data.append(f'def tail{i} : List Row := group{i} ++ tail{i+1}')
write_module('Data',['LeapsInBounds.Proofs.K12.Packed'],data)

checks = ['set_option maxHeartbeats 0','set_option maxRecDepth 20000','',
          'theorem count : tail0.length = 841 := by decide +kernel',
          'theorem lengths : tail0.all valid = true := by decide +kernel','']
checks += [f'private theorem pairs{N} : tail{N}.Pairwise (fun a b => fits a b = true) := List.Pairwise.nil']
for i in reversed(range(N)):
    checks += ['', f'private theorem chunk{i} : batch fits group{i} tail{i+1} = true := by decide +kernel',
               f'{"private " if i else ""}theorem pairs{i} : tail{i}.Pairwise (fun a b => fits a b = true) :=',
               f'  batch_sound fits group{i} tail{i+1} chunk{i} pairs{i+1}']
write_module('Checks',['LeapsInBounds.Proofs.K12.Data','LeapsInBounds.Proofs.K12.Batches'],checks)
print(f'{len(chunks)} batches, {sum(c for _,_,c in chunks)} pairs; '
      f'integer margins {min(norms)-bound} and {bound-2*maximum}; '
      f'{(target/"Data.lean").stat().st_size} data bytes')
