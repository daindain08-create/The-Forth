"""Reproduce and byte-compare the numerical checks, leaving originals untouched."""
import sys,subprocess as sp,os,tempfile,hashlib,shutil
from pathlib import Path
base=Path(__file__).resolve().parent
if sys.flags.optimize:sys.exit("Assertions are required. Please omit -O.")
for row in (base/'SHA256SUMS.txt').read_text().splitlines():
    sha,name=row.split('  ',1)
    assert hashlib.sha256((base/name).read_bytes()).hexdigest()==sha,name
print("manifest OK",flush=True)
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for s in ('exact.py','all6.cpp','stress.py','boundary.py'):shutil.copyfile(base/s,root/s)
    def run(cmd,out=None,err=None):
        def fd(s):return (root/s).open('wb') if s else None
        sp.run(cmd,cwd=root,check=True,stdout=fd(out),stderr=fd(err))
    flags=['-fopenmp']if os.getenv('USE_OMP','1')!='0' else []
    os.environ.setdefault('OMP_NUM_THREADS','6')
    run([os.getenv('CXX','g++'),'-std=c++17','-O3',*flags,'all6.cpp','-o','all6'])
    run([str(root/'all6')],'pass6.txt','count6.txt')
    for prog,output in [('exact.py','exact6.txt'),('stress.py','stress.csv'),('boundary.py','boundary.txt')]:
        run([sys.executable,'-B',prog],output)
    for f in ['count6.txt','pass6.txt','exact6.txt','tested_pairs6.csv','stress.csv','boundary.txt']:
        assert (root/f).read_bytes()==(base/f).read_bytes(),f
        print('OK',f)
print('PASS')
