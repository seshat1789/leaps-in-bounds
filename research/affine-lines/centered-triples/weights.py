import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import struct

def weights(src):
    orders=Counter()
    marks=0
    with src.open('rb') as stream:
        while chunk:=stream.read(22*16000):
            for _,_,_,m,g in struct.iter_unpack('<iQQBB',chunk):
                orders[g]+=1;marks+=m
    return dict(classes=sum(orders.values()),markings=marks,orders=dict(sorted(orders.items())),
                mass=str(sum(Fraction(n,g) for g,n in orders.items())))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);print(json.dumps(weights(p.parse_args().source)))
