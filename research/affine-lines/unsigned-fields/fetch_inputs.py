"""Fetch only the immutable catalogue inputs needed for the unsigned audit."""
import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen
from catalogue import SHA

mmib='https://raw.githubusercontent.com/gmou3/matroid-database/c6a34ea1a8eb4279479b0811378f2a834e8f0b74/src/matroid_database/'
corey='https://raw.githubusercontent.com/dcorey2814/matroidRealizationSpaces/9b1a60a9785a7be75819091c550df44ac64b6557/d3n10/data/'
pins=dict(SHA)
pins.update({'r03n03.txt':'cdbcae15105d6b781e620813c79c7e868740d4e9cc53ce6f5fcbbc12387adf4b',
             'r03n04.txt':'6d090b43483e4d8192626541c6e7f74c0405556b55e10cb9295ef34f5ea2a412',
             'r03n05.txt':'36f953ac13948307a881355413f7d79c68e7b9b3ebaa745b37de81ed41b26bc3',
             'r03n06.txt':'34c3977f65c207420323c3426d5d0b91282bb88124584d71b2d430236394342b'})
urls={s:mmib+'_all/'+s for s in pins if s.startswith('r03')}
urls.update({'unorientable10.txt':mmib+'_unorientable/r03n10.txt',
             'corey-3lines.dat':corey+'3lines_3_10.dat',
             'corey-nonrealizable.dat':corey+'nonrealizable_3_10.dat'})
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('output',type=Path)
folder=parser.parse_args().output
folder.mkdir(exist_ok=True,parents=True)
for name,url in urls.items():
    path=folder/name
    data=path.read_bytes() if path.exists() else urlopen(url,timeout=60).read()
    if hashlib.sha256(data).hexdigest()!=pins[name]:
        raise ValueError(f'File digest differs for {name}')
    if not path.exists():
        path.write_bytes(data)
    print(name,len(data))
