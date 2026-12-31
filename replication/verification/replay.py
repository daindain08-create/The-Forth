"""R1. Regenerate the four suites in private temporary copies."""
from pathlib import Path
import tempfile, shutil, sys, os, subprocess, hashlib
base=Path(__file__).resolve().parent
if not __debug__ or sys.version_info<(3,10): raise SystemExit("Python 3.10+ without -O required")
os.environ.setdefault("OMP_NUM_THREADS","4")
def check():
    for line in (base/'MANIFEST.sha256').read_text().splitlines():
        sha,name=line.split("  ",1)
        assert hashlib.sha256((base/name).read_bytes()).hexdigest()==sha, name
check()
for module in ['maximum','second','even','third']:
    print('[%s]'%module,flush=True)
    with tempfile.TemporaryDirectory() as work:
        w=Path(work)/module
        shutil.copytree(base/module,w)
        if module=='second':
            result=subprocess.check_output([sys.executable,"-B","verify.py"],cwd=w)
            assert result==(base/module/'run.log').read_bytes()
            for a in sorted((base/module).glob("*.csv")):
                assert a.read_bytes()==(w/a.name).read_bytes(),a
                print('matched',a.name)
        else:
            subprocess.run([sys.executable,'-B','replay.py'],cwd=w,check=True)
check()
subprocess.run([sys.executable, '-B', str(base/'manuscript_checks.py')], cwd=base, check=True)
print('PASS all four R1 suites and manuscript checks')
