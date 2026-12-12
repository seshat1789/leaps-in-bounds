"""Destructive edits to in-memory copies only. Never change the published inputs."""
from copy import deepcopy
from pathlib import Path
import tempfile
import json
import lzma
import sys
import io
import contextlib

from geometry import validate_clause, prove_cycle, check
from trees import audit_trees

release=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
sys.path.insert(0,str(release))
import verify as first


def audited(path):
    with lzma.open(path,'rb') as f:
        for m in json.loads(f.readline()):
            prove_cycle(m)
    return list(audit_trees([path],validate_clause))


def original(path):
    with contextlib.redirect_stdout(io.StringIO()):
        return first.verified_masks([path])


def changed():
    with lzma.open(release/'certificate-01.jsonl.xz','rb') as f:
        header=json.loads(f.readline())
        record=json.loads(f.readline())
    yield 'positive',header,record
    yield 'spurious cycle',[1]+header[1:],record
    _,cells,terms,splits,leaves,tree=record
    check(isinstance(tree,list) and len(tree)>=3,'first tree shape')
    def edit(key,data):
        r=deepcopy(record)
        r[key]=data
        return r
    yield 'blank support',header,edit(1,[])
    yield 'missing subtree',header,edit(5,tree[:-1])
    yield 'bad reference',header,edit(5,-1)
    yield 'unsupported label',header,edit(1,cells[:1])
    yield 'term is a boolean',header,edit(2,[[terms[0][0],True,*terms[0][2:]],*terms[1:]])
    bad=deepcopy(leaves)
    bad[0][-1]=0
    yield 'zero weight',header,edit(4,bad)
    bad=deepcopy(leaves)
    bad[0][-1]=-1
    yield 'negative weight',header,edit(4,bad)
    bad=deepcopy(leaves)
    bad[0][-1]*=10**30
    yield 'incorrect integer combination',header,edit(4,bad)
    ref=tree[0]
    bad=deepcopy(splits)
    bad[ref]=bad[ref][:1]
    altered=edit(3,bad)
    altered[5]=tree[:2]
    yield 'one-sided disjunction',header,altered
    yield 'exchanged proof paths',header,edit(5,[tree[0],tree[2],tree[1],*tree[3:]])
    # Manually proposed non-universal implications on two distant labels.
    for name in ['axis','cut','sharp','turn']:
        term=[name,0,20,0] + ([] if name=='axis' else [1])
        yield 'false '+name,header,[6,[0,20],[term],[[0]],[[0,1]],[0,0]]


def test_small():
    report={}
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'variant.xz'
        for name,cycles,row in changed():
            with lzma.open(path,'wt',encoding='utf-8',preset=0) as f:
                for x in (cycles,row):
                    f.write(json.dumps(x)+'\n')
            answers=[]
            for checker in (original,audited):
                try:
                    checker(path)
                except (ValueError,TypeError,IndexError) as err:
                    answers.append(str(err).replace(str(path),'record')[:90])
                else:
                    answers.append('accepted')
            print(name,answers,flush=True)
            check(all((a=='accepted')==(name=='positive') for a in answers), name)
            report[name]=answers
    return report


if __name__=='__main__':
    report=test_small()
    print(len(report)-1, 'rejected mutations and one accepted control per checker')
