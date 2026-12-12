"""Build the proof modules sequentially and replay them using check_lean.lean.

Run under the upstream Lean environment after building CircleInTriangleBasic.
"""
import argparse, hashlib, json, os, shutil, subprocess, time
from pathlib import Path

source=Path(__file__).parent.resolve()
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('directory',type=Path,help='output of generate.py')
parser.add_argument('checker',type=Path,help='path to the upstream scripts/check_lean.lean')
parser.add_argument('--lean',default='lean',help='Lean 4.36.0 executable')
parser.add_argument('--replay-only',action='store_true',help='replay an existing build of all the proof modules')
parser.add_argument('--check-inputs',action='store_true',help='check versions, inputs and module order without compiling')
parser.add_argument('--interpret-checker',action='store_true',help='use lean --run in place of building the checker executable')
parser.add_argument('--resume-at',help='first module to rebuild after an interruption')
args=parser.parse_args()
out=args.directory.resolve(strict=True)
checker=args.checker.resolve(strict=True)
lean=shutil.which(args.lean)
if lean is None:raise FileNotFoundError(args.lean)
lean=str(Path(lean).absolute())
if not os.environ.get('LEAN_PATH'):
    raise SystemExit('Set LEAN_PATH to the upstream build and its dependencies or use lake env.')
paths=[str(Path(s).resolve()) for s in os.environ['LEAN_PATH'].split(os.pathsep) if s]
env=dict(os.environ,LEAN_PATH=os.pathsep.join([str(out),*paths]),LEAN_NUM_THREADS='1')
# When the user invokes this via a toolchain manager, resolve the actual
# compiler while still in the upstream project, before changing directory.
prefix=Path(subprocess.check_output([lean,'--print-prefix'],text=True,env=env).strip())
lean=str((prefix/'bin'/('lean.exe' if os.name=='nt' else 'lean')).resolve(strict=True))
version=subprocess.check_output([lean,'--version'],text=True,env=env)
if 'version 4.36.0,' not in version and 'version 4.36.0 ' not in version:
    raise SystemExit('Expected Lean 4.36.0, found '+version.strip())
print(version.strip(),flush=True)
plan=(source/'order.txt').read_text(encoding='ascii').split()
if args.resume_at and args.replay_only:parser.error('choose at most one mode')
begin=len(plan) if args.replay_only else plan.index(args.resume_at) if args.resume_at else 0
inputs=json.loads((source/'digests.json').read_bytes())
for name,expected in inputs.items():
    path=out/name
    with path.open('rb') as f:
        h=hashlib.sha256()
        for buf in iter(lambda:f.read(1024*1024),b''):h.update(buf)
    if h.hexdigest()!=expected:raise ValueError(f'Unexpected file digest: {name}')
if args.check_inputs:
    seen=set()
    for name in plan:
        path=Path('LeapsInBounds/Proofs')
        if name!='DiskCertificates':path/='Packing27'
        path=path/(name+'.lean')
        if path.as_posix() not in inputs:raise ValueError(path)
        for line in (out/path).read_text(encoding='utf-8').splitlines():
            if line.startswith('import LeapsInBounds.Proofs.'):
                dep=line.split('.')[-1].strip()
                if dep!='CircleInTriangleBasic' and dep not in seen:
                    raise ValueError(f'{name} requires {dep}')
        seen.add(name)
    if len(seen)!=sum(key.endswith('.lean') for key in inputs):raise ValueError('incomplete module order')
    print(f'Checked {len(inputs)} file digests and the order of {len(seen)} modules. No Lean compilation or replay requested.')
    raise SystemExit(0)
start=time.monotonic()
for i,name in enumerate(plan):
    folder=Path('LeapsInBounds/Proofs')
    if name!='DiskCertificates':folder/='Packing27'
    mod=folder/name
    compiled=mod.with_suffix('.olean')
    if i<begin:
        if not (out/compiled).is_file():raise FileNotFoundError(compiled)
        continue
    print(f'{i+1}/{len(plan)} {name}',flush=True)
    subprocess.run([lean,'-j1','-o',compiled,mod.with_suffix('.lean')],cwd=out,env=env,check=True)
print('Replaying proof declarations and checking the two statements and their dependencies',flush=True)
if args.interpret_checker:
    command=[lean,'-j1','--run',checker]
else:
    # Compile only the unchanged upstream checker. The supplied proof modules
    # are consumed as data. No compiled code from the proof is linked in.
    leanc=prefix/'bin'/('leanc.exe' if os.name=='nt' else 'leanc')
    binary=out/('check_lean.exe' if os.name=='nt' else 'check_lean')
    c=out/'check_lean.c'
    env.update(LEAN_SYSROOT=str(prefix),PATH=str(prefix/'bin')+os.pathsep+os.environ['PATH'])
    checkenv=dict(env)
    checkenv.pop('LEAN_PATH',None)
    subprocess.run([lean,'-j1','-c',c,checker.name],cwd=checker.parent,env=checkenv,check=True)
    single=['-Wl,--threads=1'] if os.name=='nt' else []
    subprocess.run([leanc,'-O2',*single,'-o',binary,c],cwd=out,env=checkenv,check=True)
    command=[binary]
p=subprocess.run([*command,source/'expected.json'],cwd=out,env=env,stdout=subprocess.PIPE,check=True)
print(p.stdout.decode('utf-8'),flush=True)
if json.loads(p.stdout)!={}:raise SystemExit('The upstream checker reported errors')
print(f'Success in {time.monotonic()-start:.1f} seconds for this invocation.')
