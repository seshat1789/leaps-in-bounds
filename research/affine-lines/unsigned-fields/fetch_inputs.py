"""Fetch only the immutable catalogue inputs needed for the unsigned audit."""
import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen
from catalogue import SHA

mmib='https://raw.githubusercontent.com/gmou3/matroid-database/c6a34ea1a8eb4279479b0811378f2a834e8f0b74/src/matroid_database/'
corey='https://raw.githubusercontent.com/dcorey2814/matroidRealizationSpaces/9b1a60a9785a7be75819091c550df44ac64b6557/d3n10/data/'
urls={s:mmib+'_all/'+s for s in SHA if s.startswith('r03')}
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
    if hashlib.sha256(data).hexdigest()!=SHA[name]:
        raise ValueError(f'File digest differs for {name}')
    if not path.exists():
        path.write_bytes(data)
    print(name,len(data))
