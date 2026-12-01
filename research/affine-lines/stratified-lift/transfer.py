"""Build the sparse parent-to-child incidence transfer with unit source masses."""
import sys, sqlite3, collections
from pathlib import Path
base=Path(__file__).resolve().parent
LIFT=base
sys.path.append(str(LIFT))
import lift
import pickle
def build(cache):
    conn=sqlite3.connect(cache/'transfer.sqlite')
    conn.execute("create table if not exists parents(shape text primary key, roles blob)")
    conn.execute("create table if not exists state(key integer primary key, data blob)")
    existing=conn.execute("select data from state where key=1").fetchone()
    pool=pickle.loads(existing[0]) if existing else {}
    finished={r[0] for r in conn.execute("select shape from parents")}
    tab=LIFT/'baseline-masses.tsv'
    entries=list(zip(lift.initial(tab),tab.read_text().splitlines()))
    for i,((old,_),row) in enumerate(entries):
        key=row.split()[0]
        if key in finished:continue
        normal=lift.twin_normalizer(10,old)
        roles=collections.Counter()
        for bits,count in lift.geometry(10,old,True):roles[normal(bits)]+=count
        items=collections.Counter()
        for bits,count in roles.items():
            support=set(bits)-{0}
            flats=tuple(sorted((set(old)-support)|{a|1024 for a in support}))
            colors,c=lift.child_geometry(11,flats,10,pool)
            items[(colors,lift.geometry(11,flats),c)]+=count
        conn.execute("insert into parents values(?,?)",(key,pickle.dumps(items,4)))
        if i%64==0 or i==len(entries)-1:
            conn.execute("insert or replace into state values(1,?)",(pickle.dumps(pool,4),))
            conn.commit()
            print(i,flush=True)
if __name__=='__main__':
    folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True,parents=True);build(folder)




