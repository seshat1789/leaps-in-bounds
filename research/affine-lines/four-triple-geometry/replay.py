"""Replay the complete integer realization cover from the canonical four-triple census."""
import argparse,hashlib,json,subprocess
from pathlib import Path
from audit import verify
from adapter import prepare
HERE=Path(__file__).resolve().parent
def sha(file):
 h=hashlib.sha256()
 with file.open('rb') as f:
  for block in iter(lambda:f.read(1<<20),b''):h.update(block)
 return h.hexdigest()
def records(file):
 with file.open('rb') as f:
  while block:=f.read(17*65536):
   if len(block)%17:raise ValueError(f'Truncated class stream: {file}')
   for i in range(0,len(block),17):yield block[i:i+17]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('cache',type=Path)
 p.add_argument('--csc',default='csc');p.add_argument('--runner');p.add_argument('--python-audit',action='store_true')
 p.add_argument('--batch',help='Replay one reference batch, e.g. 139264/00003569ac')
 p.add_argument('--verify-sources-only',action='store_true',help='Check public census source hashes without writing streams or running geometry')
 a=p.parse_args();ref=json.loads((HERE/'reference.json').read_text());cache=a.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
 if a.batch and a.batch not in ref['batches']:p.error('Unknown batch')
 legacy=(a.catalog/'batches').is_dir()
 if a.verify_sources_only and legacy:p.error('--verify-sources-only requires a public census output directory')
 if not legacy:prepare(a.catalog,cache,ref['batches'],a.batch,not a.verify_sources_only)
 if a.verify_sources_only:
  print('All historical source digests for the selected shapes matched.');return
 runner=[a.runner] if a.runner else []
 for mode in ('LEGACY','MAXIMUM','EXPANDED','CHECK'):
  sources=['Check.cs'] if mode=='CHECK' else ['Phase.cs','Realize.cs']
  options=['-define:'+mode] if mode in ('LEGACY','MAXIMUM') else []
  subprocess.run([a.csc,'-optimize+','-r:System.Numerics.dll','-out:'+str(cache/(mode+'.exe')),*options,*[HERE/f for f in sources]],check=True)
 totals={};exclude={}
 for key,item in ref['batches'].items():
  if a.batch and key!=a.batch:continue
  batch,shape=key.split('/');dest=cache/batch/shape;dest.mkdir(parents=True,exist_ok=True)
  cur=dest/'eligible.bin'
  if legacy:
   if shape not in exclude:
    exclude[shape]=set(records(a.catalog/'seeds'/(shape+'.bin')))|set(records(a.catalog/'negative'/(shape+'.bin')))
   with cur.open('wb') as out:
    for row in records(a.catalog/'batches'/batch/(shape+'.bin')):
     if row not in exclude[shape]:out.write(row)
  assert sha(cur)==item['sourceSHA256']
  group=totals.setdefault(shape,{'rational':0,'rationalMarks':0})
  for j,run in enumerate(item['passes']):
   folder=dest/str(j);mode,rounds=run['mode'],run['rounds']
   subprocess.run(runner+[cache/(mode+'.exe'),cur,folder,str(rounds),shape],check=True)
   if a.python_audit:audit=verify(cur,folder,shape)
   else:audit=json.loads(subprocess.check_output(runner+[cache/'CHECK.exe',cur,folder,shape],text=True))
   for k,v in audit.items():assert v==run[k],(key,j,k)
   assert sha(folder/'coords.bin')==run['coordinatesSHA256']
   cur=folder/'hard.bin';assert sha(cur)==run['hardSHA256']
   group['rational']+=audit['exact'];group['rationalMarks']+=audit['markings']
  assert cur.stat().st_size==0,key
 if not a.batch:assert totals==ref['totals']
 print(json.dumps(totals,indent=2))
if __name__=='__main__':main()
