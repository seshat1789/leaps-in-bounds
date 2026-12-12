"""Construct small, deliberately invalid Lean proof inputs for a negative test."""
from pathlib import Path
import copy,sys
out=Path(sys.argv[1]).resolve()
data=out/'data'
target=out/'LeapsInBounds/Proofs/Packing27'
preamble="""import LeapsInBounds.Proofs.Packing27.Transfer001
import LeapsInBounds.Proofs.Packing27.CoverBuild

set_option Elab.async false
set_option maxHeartbeats 0
set_option maxRecDepth 8192
"""
commands=[]
def put(name,kind,records):
    path=f'data/Fault_{name}.in'
    (out/path).write_bytes(''.join(' '.join(map(str,row))+'\n' for row in records).encode())
    commands.append(f'run_cmd Lean.Elab.Command.liftCoreM <| K27.{kind}.generate "{path}"')

with (data/'Block001.in').open('rb') as f:
    def get():
        _,_,s,n=map(int,next(f).split())
        return s,[list(map(int,next(f).split())) for _ in range(n)]
    s,steps=get()
    while True:
        t,split=get()
        choices=[j for j,x in enumerate(split) if x[0]==1 and len(x)>3]
        if choices:break
def arithmetic(label,i,mask,rows):
    put(label,'Direct',[[80,i,mask,len(rows)],*rows])
arithmetic('cycle_ok',1,s,steps)
arithmetic('split_ok',2,t,split)
weight=copy.deepcopy(steps)
weight[0][2]+=1<<10
arithmetic('weight',3,s,weight)
arithmetic('gate',4,s,steps[:-1])
arithmetic('mask',5,s&(s-1),steps)
repeated=copy.deepcopy(split)
gate=repeated[choices[0]]
gate[3]=gate[2]
arithmetic('branch',6,t,repeated)
put('image','TransferBuild',[[0,10,1,s,0]])
with (data/'Cover001.in').open('rb') as f:
    rows=[list(map(int,next(f).split())) for _ in range(7)]
assert rows[6][1]==2 and all(r[1]==3 for r in rows[:6])
put('cover_ok','CoverBuild',rows)
terminal=rows[0]
assert terminal[3]&terminal[5]&terminal[6]
put('one','CoverBuild',[[100,*terminal[1:-1]]])
put('tree','CoverBuild',[[101,*rows[6][1:-2]]])
put('disjoint','CoverBuild',[[102,3,terminal[2]|terminal[5],*terminal[3:]]])
(target/'Faults.lean').write_bytes((preamble+'\n'.join(commands)+'\n').encode())
for i,c in enumerate(commands,preamble.count('\n')+1):print(i,c.split('_')[-1])
