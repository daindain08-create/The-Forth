"""Regenerate the tables and the two supplementary checks. Python 3.10 or newer."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys, os, subprocess as sp, hashlib
root = Path(__file__).resolve().parent
if not __debug__: raise RuntimeError("Run without -O")
os.environ.setdefault("OMP_NUM_THREADS","4")
if (root/"SHA256SUMS.txt").exists():
    for row in (root/"SHA256SUMS.txt").read_text().splitlines():
        h,p=row.split("  ",1)
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
    print("Verification files match the manifest.",flush=True)
with TemporaryDirectory() as tmp:
    tmp=Path(tmp)
    def output(*cmd):
        return sp.run(list(map(str,cmd)),cwd=tmp,check=True,stdout=sp.PIPE).stdout
    def same(b,ref):
        assert ref.read_bytes()==b,ref
        print(ref.name,"matched",flush=True)
    same(output(sys.executable,"-B",root/"boundary.py"),root/"boundary.txt")
    sp.run([sys.executable,"-B",root/"core"/"verify.py"],cwd=tmp,check=True)
    same(output(sys.executable,"-B",root/"anchors.py"),root/"anchors.txt")
    q=root/"check4"
    output("g++","-O3","-fopenmp","-std=c++17",q/"audit.cpp","-o",tmp/"audit")
    same(output(tmp/"audit"),q/"audit.txt")
    assert hashlib.sha256((tmp/"pairs.csv").read_bytes()).hexdigest()=="577775cfaad7c4ecef6195c64660231a0bc5ca941fbfb868052b3bdb5fddf5ab"
    print("Unreduced four-vertex enumeration matched all recorded rows by digest.",flush=True)
    q=root/"check5"
    same(output(sys.executable,"-B",q/"examples.py"),q/"reference"/"examples.txt")
    output("g++","-std=c++17","-O3","-fopenmp",q/"screen5.cpp","-o",tmp/"screen5")
    same(output(tmp/"screen5"),q/"reference"/"screen5.csv")
    same((tmp/"costs5.csv").read_bytes(),q/"reference"/"costs5.csv")
print("All checks passed.")
