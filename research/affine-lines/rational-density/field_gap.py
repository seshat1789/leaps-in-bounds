"""Sum the disjoint necessarily irrational sectors using their released receipts."""
import argparse
import json
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('ten', type=Path, help='weight-ten-fields/reference.json')
    p.add_argument('eleven', type=Path, help='weight-eleven-fields/reference.json')
    p.add_argument('dense', type=Path, help='dense-fields/full-reference.json')
    a = p.parse_args()
    ten, eleven, dense = (json.loads(f.read_bytes()) for f in (a.ten, a.eleven, a.dense))
    keys = ('classes','markings','chamberOrbits')
    assert dense['columns'] == ['projective','horizon_orbits','point_order_types']
    assert set(ten) == {'rational','irrationalPerles','nonreal'}
    assert set(eleven) == {'rational','irrationalPerles','irrationalOutsidePerles','nonreal'}
    contributions = [[ten['irrationalPerles'][k] for k in keys],
                     [eleven['irrationalPerles'][k]+eleven['irrationalOutsidePerles'][k] for k in keys],
                     dense['all']['irrational']]
    totals = [sum(col) for col in zip(*contributions)]
    assert contributions == [[37,338,1175],[119,1170,3979],[42,370,1195]]
    assert totals == [198,1878,6349]
    print(dict(zip(keys,totals)))

if __name__ == '__main__':
    main()
