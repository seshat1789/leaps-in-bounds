import json,sys,time,subprocess
from pathlib import Path
base=Path(sys.argv[1])
verifier_command=sys.argv[2:]
with subprocess.Popen(verifier_command,stdin=subprocess.PIPE,bufsize=262144) as verifier,(base/'classes.jsonl').open('rb') as classes:
    buf=b''
    while True:
        line=classes.readline()
        if line:
            buf+=line
            if buf.endswith(b'\n'):
                r=json.loads(buf);buf=b''
                verifier.stdin.write(f"{r['word']} {r['g']} {r['F']} {r['orbits']}\n".encode())
                continue
        if not line and (base/'finished').exists():
            assert not buf
            break
        time.sleep(.2)
    verifier.stdin.close()
    if verifier.wait():raise SystemExit(verifier.returncode)

