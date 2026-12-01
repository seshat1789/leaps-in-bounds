"""Verify direct lower endpoint values from the original uncached geometry entry point."""
import json,subprocess,sys
from pathlib import Path
here=Path(__file__).parent.resolve()
cache=Path(sys.argv[1]).resolve();out=cache/'direct-reference.json'
subprocess.run([sys.executable,here/'lift.py',cache/'updated-masses.tsv','--output',out],check=True)
direct=json.loads(out.read_text());reported=json.loads((here/'reference.json').read_text())
winning=reported['upper_dimensions']
if direct['strongestLower']!=winning['lower'] or direct['mass']!=winning['mass'] or direct['raw']!=winning['terms'][:3]:raise ValueError('independent endpoint mismatch')
if direct['childInvariantBuckets']!=winning['buckets'] or direct['inputSha256']!=reported['table_sha256']:raise ValueError('coverage mismatch')
if [direct['n11RemarkFace'],direct['n12TrailingFace'],direct['n12RemarkTwoFaces']]!=[winning['terms'][3]+45438888366,winning['terms'][4]+6081237892790,winning['terms'][5]+6081237892790]:raise ValueError('alternative branches differ')
print('All six direct branches and the strongest endpoints match.')
