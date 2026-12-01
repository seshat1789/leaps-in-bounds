"""Integer-ceiling reaggregation independent of the original lift endpoint code."""
from collections import Counter,defaultdict
from fractions import Fraction
from math import ceil
import pickle,sqlite3
def endpoints(cache,masses):
    buckets=defaultdict(Counter)
    with sqlite3.connect(cache/'transfer.sqlite') as db:
        seen=set()
        for key,payload in db.execute('select shape,roles from parents'):
            key=int(key,16);seen.add(key)
            for (labels,geometry,mark),count in pickle.loads(payload).items():
                buckets[labels,geometry][mark]+=masses[key]*count
    if seen!=set(masses):raise ValueError('incomplete source coverage')
    branches=[0]*6;total_mass=Fraction()
    for (labels,(faces,edges,vertices,lines,incidences,isolates)),marks in buckets.items():
        colors=Counter(labels);uniform=isolates==11
        mass=max(w/colors[color] for color,w in marks.items())
        if uniform:
            exact=Fraction(458557589,11)
            if mass>exact:raise ValueError('uniform overcount')
            mass=exact
        total_mass+=mass
        cells=faces+edges+vertices
        if not uniform:branches[0]+=sum(ceil(mass*n) for n in colors.values())
        branches[1]+=ceil(mass*(cells-uniform*faces))
        branches[2]+=ceil(mass*(cells*cells-vertices-uniform*faces*faces))
        daughter_mass=mass*faces/(isolates+1)
        extra=11*lines-incidences
        daughter_faces=faces+21+extra
        daughter_nonfaces=edges+22+3*extra+vertices
        if not uniform:
            branches[3]+=ceil(12*daughter_mass)
            branches[5]+=ceil(13*daughter_mass*daughter_faces/(isolates+2))
        branches[4]+=ceil(daughter_mass*(daughter_nonfaces+(not uniform)*daughter_faces))
    gp=(458563912,45438888365,6081237892789)
    lower=(branches[0]+gp[0]+1,max(branches[1],branches[3])+gp[1]+1,max((branches[2]+11)//12,branches[4],branches[5])+gp[2]+1)
    return dict(mass=str(total_mass),terms=branches,buckets=len(buckets),lower=lower)
