"""Falsification tests for the grid certificate. Run python -B mutate_grid.py."""
import copy
from verify_grid import read,tree,coordinate_table,require,census
from branchcheck import valid_cut,trim_step,lp_step
from check22 import initial_boxes,vertices,V
packet=read('tree-2-4.json')
ref=coordinate_table()
cases={}
def reject(name,call):
    try:call()
    except (ValueError,ArithmeticError) as e:
        cases[name]=str(e)
        return
    raise AssertionError('accepted '+name)
def attack(name,change):
    obj=copy.deepcopy(packet)
    change(obj)
    reject(name,lambda:tree(obj,ref))
attack('claim whole cell as local',lambda obj:obj.update(proof=[['local']]))
attack('empty branch',lambda obj:obj['proof'][-1][-2].clear())
attack('missing split',lambda obj:obj['proof'].pop())
attack('split outside edge',lambda obj:obj['proof'][-1].__setitem__(3,0))
attack('remove occupied cell',lambda obj:obj.update(mask=obj['mask']-1))
attack('uncertified cut',lambda obj:obj['proof'][1][1][0].__setitem__(4,10**18))
attack('negative multiplier',lambda obj:obj['proof'][1][2][0][1][0].__setitem__(1,-1))
attack('omit split child',lambda obj:obj['proof'][-1].pop())
attack('swap split sides',lambda obj:obj['proof'][-1].__setitem__(slice(-2,None),obj['proof'][-1][-2:][::-1]))
b=initial_boxes(packet['mask'])
reject('unsupported infeasibility',lambda:lp_step(b,[],[[-1,[]]]))
reject('false pair leaf',lambda:trim_step(b,[[0,5,6,0]]))
reject('false trim',lambda:trim_step(b,[[1,5,0,500]]))
catalog=read('census.json')
reject('drop census proofs',lambda:census.verify({**catalog,'proofs':[]}))
# On a segment relative to a fixed point,
# a clipped endpoint can be the only violation. Build a difference
# segment with x=0 at one end and x=100000 at the other. The cut at
# x=90000 would discard far points even though no discarded original
# vertex is far. A cut at 70000 is justified by convexity.
from check22 import S
line=(0,0,S-100000,100000,0,S)
point=(0,0,S,0,0,S)
require(70000**2<V<90000**2,'example scale')
require(not valid_cut(line,point,1,0,90000),'lost chord intersection')
require(valid_cut(line,point,1,0,70000),'rejected valid clip')
require(valid_cut(line,point,-1,0,-100000),'rejected redundant bound')
for name,why in cases.items():print(name,'->',why[:110])
print(len(cases),'malformed cases rejected and three segment tests passed')
