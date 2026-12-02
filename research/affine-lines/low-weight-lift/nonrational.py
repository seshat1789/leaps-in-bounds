"""Run the same certified transfer restricted to hereditary failure of rational realizability."""
import sqlite3
from collections import Counter
from fractions import Fraction
from pathlib import Path
import pickle
def nonrational(cache,shapes,upper,independent=False):
    from aggregate import endpoints
    from isolate_counts import refined
    dst=cache/'irrational'
    dst.mkdir(exist_ok=True)
    with sqlite3.connect(cache/'transfer.sqlite') as base, sqlite3.connect(dst/'transfer.sqlite') as db:
        db.execute('create table if not exists parents(shape text primary key, roles blob)')
        for k in shapes:
            row=base.execute('select shape,roles from parents where shape=?',(f'{k:x}',)).fetchone()
            assert row
            assert all(geo[-1]<11 for (labels,geo,c) in pickle.loads(row[1]))
            db.execute('insert or replace into parents values(?,?)',row)
        assert db.execute('select count(*) from parents').fetchone()[0]==len(shapes)
    d=endpoints(dst,shapes)
    s=refined(dst,shapes)
    # No uniform child or all-parallel arrangement contains an irrational minor.
    constants=(458563913,45438888366,6081237892790)
    low=[v-u for v,u in zip(d['lower'],constants)]
    low[1]=max(low[1],s['n11']-constants[1]);low[2]=max(low[2],s['n12']-constants[2])
    if independent:
        from audit_isolate import audit
        p=dst/'masses.tsv'
        p.write_bytes(''.join(f'{k:x} {v.numerator} {v.denominator}\n' for k,v in sorted(shapes.items())).encode())
        bins=audit(dst,p)
        for n in (12,13):
            assert {str(k):x for k,x in bins[n].items()}==s[f'n{n-1}_buckets']
    return dict(irrational_marked_lower=low,real_upper=upper,rational_upper=[v-x for v,x in zip(upper,low)]),s
