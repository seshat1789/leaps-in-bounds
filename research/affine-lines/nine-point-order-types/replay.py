"""Count actual acyclic order types by arithmetic status from the original FMM classification."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from itertools import combinations
from zipfile import ZipFile
import subprocess,json
HERE=Path(__file__).resolve().parent
DIGEST={'positive':'297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139',
        'negative':'a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7'}
PERLES=b'0000++++++++++++0++++++++++0--+----++++++++0-+0---+++0+++++++++++0++0--0+++++-++++++'
def main():
    p=ArgumentParser(description=__doc__)
    for k in ['positive','negative','out']:p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--independent-csc',help='Compile and run the independent circuit and frame audit')
    p.add_argument('--mono',action='store_true')
    a=p.parse_args()
    with TemporaryDirectory() as temp:
        cache=Path(temp)
        for name in DIGEST:
            path=getattr(a,name)
            assert sha256(path.read_bytes()).hexdigest()==DIGEST[name]
            with ZipFile(path) as z:
                member,=z.namelist()
                words=z.read(member).splitlines()
            if name=='negative':
                assert len(words)==274
                triples=sorted(combinations(range(9),3),key=lambda t:t[::-1])
                flip=bytes.maketrans(b'+-',b'-+')
                words=[bytes(flip[v] if (sum(t)-3)%2 else v for t,v in zip(triples,reversed(row),strict=True)) for row in words]
            else:
                assert len(words)==460779 and words[456115]==PERLES
            wordsfile=cache/(name+'-parents.txt')
            wordsfile.write_bytes(b'\n'.join(words)+b'\n')
            if name=='negative' and a.independent_csc:
                exe=cache/'Independent.exe'
                subprocess.run([a.independent_csc,'-nologo','-optimize+','-out:'+str(exe),HERE/'Independent.cs'],check=True)
                raw=subprocess.check_output((['mono'] if a.mono else [])+[exe],
                    input=b'\n'.join(words+[PERLES])+b'\n')
                records=[tuple(map(int,row.split())) for row in raw.splitlines()]
                if len(records)!=275 or records[-1]!=(2,26,15):
                    raise ValueError('Independent frame audit disagrees on Perles or input length')
                counts=[sum(row[2] for w,row in zip(words,records) if (b'0' in w)==degenerate) for degenerate in (False,True)]
                if counts!=[13,8260]:
                    raise ValueError(f'Independent nonreal chamber totals disagree: {counts}')
            subprocess.run(['node',HERE/'actions.cjs','9',wordsfile,cache/(name+'-actions.txt')],check=True)
        subprocess.run(['node',HERE/'chambers.cjs',cache,'9',a.out],check=True)
    result=json.loads(a.out.read_text())
    assert result['sum']==15296266
    groups=result.pop('groupTotals')
    result['inputArchiveSHA256']=DIGEST
    result['statusBySector']={}
    for sector in ['uniform','degenerate','all']:
        def total(status):
            return sum(row['orbits'] for key,row in groups.items() if key.startswith(status+'-') and (sector=='all' or key.endswith('-'+sector)))
        rational,irrational,nonreal=map(total,['rational','irrational','nonreal'])
        result['statusBySector'][sector]=dict(abstract=rational+irrational+nonreal,real=rational+irrational,rational=rational,irrationalOnly=irrational,nonreal=nonreal)
    result['projectiveClassDetails']=groups
    a.out.write_text(json.dumps(result,indent=2)+'\n')
    print(result['statusBySector'])
if __name__=='__main__':main()

