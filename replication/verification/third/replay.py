"""Run in a working copy, using Python 3.10 or later. No external packages."""
from pathlib import Path
import subprocess, sys, difflib, hashlib
base = Path(__file__).resolve().parent
if not __debug__ or sys.version_info<(3,10): raise SystemExit("Use Python 3.10+ without -O")
if sys.argv[1:] not in ([],['--quick']): raise SystemExit('replay.py [--quick]')
for name, args in [('witness.csv',[]),('full.csv',['--full'])]:
    if args and '--quick' in sys.argv: continue
    expected=(base/name).read_bytes()
    raw=subprocess.check_output([sys.executable,'-I','-B',str(base/'verify.py')]+args,cwd=base)
    raw=raw.replace(b'\r\n',b'\n')
    if raw!=expected:
        print(''.join(difflib.unified_diff(expected.decode().splitlines(True),raw.decode().splitlines(True),fromfile=name,tofile='recomputed')))
        raise SystemExit('FAIL '+name)
    print('PASS', name, len(raw.splitlines())-1, 'rows', hashlib.sha256(raw).hexdigest(),flush=True)
if '--quick' in sys.argv: print('Skipped full.csv.')
