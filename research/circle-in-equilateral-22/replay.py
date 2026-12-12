"""Check the exact 22-site frame, its free positions and the local certificate.

Run python -B replay.py from this folder. Requires Python 3.11 or newer,
standard library only. Replaying a frozen certificate requires no optimizer.
"""
from pathlib import Path
import copy,hashlib,json,sys,subprocess
import verify_dual
base=Path(__file__).resolve().parent

def require(test,reason):
    if not test:raise ValueError(reason)
def run(*items):
    cmd=[sys.executable,'-X','utf8','-B',*items]
    r=subprocess.run(cmd,cwd=base,check=True,capture_output=True,timeout=300)
    return r.stdout.decode("utf-8").replace("\r\n","\n").strip()

def check():
    if not __debug__:raise ValueError('Run without -O')
    scalar=json.loads(run('frame.py'))
    boundary=run('boundary.py')
    link=run('link.py')
    stress=json.loads(run('stress.py'))
    data=json.loads((base/'weights.json').read_bytes(),object_pairs_hook=verify_dual.unique_keys)
    local=verify_dual.verify(data,1000)
    require(local['signed_directions']==204 and local['closed_radius']=='1/20','unexpected local result')
    failures={}
    def reject(key,mutate):
        broken=copy.deepcopy(data)
        mutate(broken)
        try:verify_dual.verify(broken,1000)
        except ValueError as exc:
            failures[key]=str(exc)
            return
        raise ValueError(f'negative control accepted: {key}')
    reject('one_lost_direction',lambda p:p['rows'].pop())
    reject('negative_weight',lambda p:p['rows'][0].__setitem__(0,-1))
    reject('understate_scale',lambda p:p.update(scale=p['scale']//10))
    reject('zero_all_weights',lambda p:p.update(rows=[[0]*47 for _ in range(204)]))
    reject('overstate_radius',lambda p:p.update(denominator=1))
    reject('reverse_rows',lambda p:p['rows'].reverse())
    return dict(construction=scalar,arcs=boundary,stress_matrix=link,stress=stress,local=local,negative_controls=failures)
if __name__=='__main__':
    rec=check()
    if sys.argv[1:]==['--record']:
        (base/'replay.json').write_bytes((json.dumps(rec,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())
    else:
        require(rec==json.loads((base/'replay.json').read_bytes()),'replay results changed')
    print(rec['local'])
    print(len(rec['negative_controls']),'negative controls rejected')
