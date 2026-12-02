import json,itertools,math,sys
from fractions import Fraction
from pathlib import Path
w=Path(__file__).parent.resolve()

import char_zero_chart as C
for row in json.loads((w/'cubic-lower.json').read_bytes()):
 H=C.verify_relation(row['relation']);j=row['variable'];coeff=[Fraction(0)]*4
 for mon,c in H.items():
  C.test(not any(v for i,v in enumerate(mon) if i!=j) and mon[j]<=3,'Nonunivariate')
  coeff[mon[j]]=c
 L=math.lcm(*(v.denominator for v in coeff));a,b,c,d=[int(q*L) for q in coeff]
 C.test(a*d,'Polynomial must have nonzero constant and cubic coefficients')
 for p in (v*s for v in range(1,abs(a)+1) if a%v==0 for s in (-1,1)):
  for q in (v for v in range(1,abs(d)+1) if d%v==0):
   C.test(a*q**3+b*p*q*q+c*p*p*q+d*p**3,'Rational root')
print('Every characteristic-zero realization of each of the ten unsigned patterns contains a cubic field.')

