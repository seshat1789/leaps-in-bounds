"""Read the four published receipts and apply the certified Perles deductions."""
import argparse
import json
from pathlib import Path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('perles','line_lower','line_upper','orders'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    def read(name):return json.loads(getattr(args,name).read_text())
    perles=read('perles');family=perles['real_irrational'];orders=read('orders')
    assert len(set(perles['real_keys']))==family['projective']==111
    assert len(set(perles['nonreal_keys']))==7
    assert not(set(perles['real_keys'])&set(perles['nonreal_keys']))
    real_lines=[read('line_lower')['nine'],read('line_upper')['upperAfter']]
    real_orders=[orders['lower'],orders['upper']]
    assert real_orders==[orders['independent'][s] for s in ('lower','upper')]
    result=dict(integer_nine_lines=[x-family['markings'] for x in real_lines],
                rational_ten_point_order_types=[x-family['chamber_orbits'] for x in real_orders])
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
