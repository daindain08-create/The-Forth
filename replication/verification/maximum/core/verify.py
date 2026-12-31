"""Portable replay with Python 3.10+ and g++ 11+, no network or extra Python dependencies."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os,sys,subprocess,csv,hashlib
if not __debug__:raise RuntimeError("Assertions must be on")
root=Path(__file__).resolve().parent
if (root/'SHA256SUMS.txt').exists():
 for line in (root/'SHA256SUMS.txt').read_text().splitlines():
  h,name=line.split('  ',1);assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
 print('Manifest OK')
with TemporaryDirectory() as tmp:
 t=Path(tmp)
 env=os.environ.copy();env.setdefault('OMP_NUM_THREADS','6')
 def run(*args):subprocess.run(list(map(str,args)),check=True,cwd=t,env=env)
 for source in ('finite','short','filter'):
  run('g++','-std=c++17','-O3','-fopenmp',root/(source+'.cpp'),'-o',t/source)
  run(t/source,t)
 run(sys.executable,'-B',root/'direct.py',t)
 def rows(name):
  with (t/(name+'.csv')).open() as f:return [list(map(int,r))for r in list(csv.reader(f))[1:]]
 for n,m in [(2,1),(3,2),(4,4)]:
  r=[(p,k,count)for nn,p,k,count in rows('all4')if nn==n]
  assert max(k for p,k,count in r)==m
  assert len([v for v in rows('orbits') if v[0]==n])==1
  assert sum(c for p,k,c in r if k==m)=={2:2,3:6,4:24}[n]
  if n>=3:assert any(k==-1 for p,k,c in r)
 assert rows('filter')==[[4,25575,96,48,24,24,24],[5,18077431,240,240,120,120,120]]
 names=sorted(p.name for p in t.glob('*.csv'))
 assert len(names)==8 and set(names)==set(p.name for p in (root/'results').glob('*.csv'))
 for name in names:
  assert (t/name).read_bytes()==(root/'results'/name).read_bytes(),name
  print(name,len((t/name).read_text().splitlines())-1)
 print('PASS 8 tables')
