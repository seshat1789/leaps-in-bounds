import json
from pathlib import Path
import sys
w=Path(sys.argv[1])
rows=[json.loads(s) for s in (w/'classes.jsonl').read_text().splitlines()]
(w/'control.txt').write_bytes(''.join(f"{r['word']} {r['g']} {r['F']} {r['orbits']}\n" for r in rows).encode())
