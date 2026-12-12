"""Additional independent algebraic tests. Run alongside the research folders."""
from pathlib import Path
import json,sys,hashlib,subprocess
here=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError("Enable Python assertions for this test")
def run(parent):
    records={}
    cases=[(16,'radical_audit','X=(A+3*u*u-B)/(6*u)','X=-(A+3*u*u-B)/(6*u)','spurious radical lift'),
           (16,'radical_audit','(Q(119,100),Q(119,100))','(Q(1,100),Q(1,100))','distance'),
           (18,'bridge','center = system.enclosure()','center = list(system.enclosure());center[0]+=Fraction(1,10**24)','disjoint'),
           (19,'degree','3**(2*j-k)','4**(2*j-k)','unexpected primitive separation polynomial')]
    for n,name,src,bad,err in cases:
        d=parent/f'circle-in-equilateral-{n}'
        script=d/(name+'.py')
        if name not in records:
            p=subprocess.run([sys.executable,'-X','utf8','-B',script],cwd=d,capture_output=True,check=True)
            out=json.loads(p.stdout)
            if name=='bridge':assert out['status']=='contained'
            records[name]=dict(sha256=hashlib.sha256(script.read_bytes()).hexdigest(),output=out,rejections=[])
        text=script.read_text(encoding='utf-8')
        assert text.count(src)==1
        p=subprocess.run([sys.executable,'-X','utf8','-B','-'],cwd=d,input=text.replace(src,bad).encode(),capture_output=True)
        assert p.returncode and err.encode() in p.stdout+p.stderr,(n,p.returncode,p.stdout,p.stderr)
        records[name]['rejections'].append(dict(original=src,replaced=bad,expected=err))
    return records
if __name__=='__main__':
    root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here
    rec=run(root)
    if len(sys.argv)>2:
        out=Path(sys.argv[2])
        out.write_bytes((json.dumps(rec,indent=2,sort_keys=True)+'\n').encode())
    else:
        assert rec==json.loads((root/'triangle-algebra-checks.json').read_bytes())
    print('Independent algebraic tests passed. Four deliberate errors rejected.')
