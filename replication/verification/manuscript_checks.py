"""Small, independent checks for R1. Standard library only, no input length cap is used as an upper bound."""
from collections import Counter
from csv import DictReader
from pathlib import Path
from itertools import product
base=Path(__file__).resolve().parent
if not __debug__: raise SystemExit("Run without -O")

def legal(w,G):
    return all((x,y) in G for x,y in zip(w,w[1:]))
def words(n,G,k):
    w=[(x,) for x in range(n)]
    for _ in range(k-1):
        w=[v+(b,) for v in w for b in range(n) if (v[-1],b) in G]
    return w
def dist(x,y):return sum(i!=j for i,j in zip(x,y,strict=True))
def W4cost(w):
    return min(dist(w,z) for z in words(4,G,len(w)))
def digits(s):return tuple(map(int,s))
def cycle(n):return {(i,(i+1)%n) for i in range(n)}
def local(n,G):
    L,R=set(),set()
    for x,y in set(product(range(n),repeat=2))-G:
        def joins(i,j):return any((i,b) in G and (b,j) in G for b in range(n))
        if all(joins(u,y) for u,v in G if v==x): L.add((x,y))
        if all(joins(x,v) for u,v in G if u==y): R.add((x,y))
    return L,R
def rows(name):
    with (base/name).open() as f: return list(DictReader(f))

G=cycle(4)|{(0,2)}
H=G|{(1,3),(3,1)}
w=digits("302313023")
u,v=w[:5],w[5:]
assert legal(w,H) and len(words(4,G,9))==20
assert [W4cost(a) for a in [u,v,w]]==[1,0,5]
for a,b in [(u,'30230'),(v,'3023'),(w,'023023023')]:
    assert legal(digits(b),G) and dist(a,digits(b))==W4cost(a)
assert [i for i in range(1,9) if W4cost(w)-W4cost(w[:i])-W4cost(w[i:])==4]==[4,5]
w+=digits('0230')
assert legal(w,H) and W4cost(w)==5
for j in range(5):
    cut=5+j
    assert legal(w[cut-j:cut+j],G)
    assert (W4cost(w[:cut]),W4cost(w[cut:]))==(1+j,0)
z=digits('0131302')
assert legal(z,H) and [W4cost(a) for a in [z[:4],z[4:],z]]==[2,0,4]
assert [min(dist(z,v) for v in words(4,G,7) if v[-1]==i) for i in range(4)]==[5,5,4,5]
assert (2,3) not in {(x,y) for x,i in H for j,y in H if i==j}
print('Opening, two optimal cuts, changed endpoints, five window positions: PASS')

W=Counter()
for d in rows('maximum/core/results/all4.csv'):
    if d['n']=='4':W[int(d['M'])]+=int(d['number'])
assert W=={1:2055230,2:4716,4:24,-1:39024}
D=rows('even/tested_pairs6.csv')
assert Counter(int(d['M']) for d in D)=={1:34,10:6,12:4,18:1}
assert len(rows('second/witness.csv'))==114
assert [(int(d['n']),int(d['M'])) for d in rows('third/full.csv')]==[(6,12),(6,11),(8,30),(8,29)]
print('Tables and counts after the six-vertex filter: PASS')
for n,B,S,N in [(6,18,12,5),(7,28,23,4),(8,40,30,9),(9,54,47,6)]:
    assert B==n*(n-3) and S==((n-2)*(n-3) if n%2==0 else (n-2)**2-2) and N==B-S-1

for n in range(4,65):
    G=cycle(n)|{(0,2)}
    assert set.union(*local(n,G))=={(n-1,1),(1,3)}
    assert not set.union(*local(n,G|{(1,3)}))
    if n%2 and n>=5:
        for J,A in [({0},{-1,1}),({0,2},{1}),({0,1,2},set()),({0,1},{-1,2})]:
            skip=lambda S:{(i%n,(i+3)%n) for i in S}
            assert set.union(*local(n,cycle(n)|skip(J)))==skip(A)
    if n<6 or n%2: continue
    p=n-2
    T=cycle(p)|{(0,p),(p,p+1),(p+1,2)}
    a,b,d,f=(p,1),(1,p+1),(0,p+1),(p,2)
    assert local(n,T)==({b,f},{a,d})
    for arc in (a,b): assert local(n,T|{arc})==({f},{d})
    # Boolean rows represented by bits, advanced exactly one step at a time.
    out=[[y for x,y in T if x==i] for i in range(n)]
    m=[1<<i for i in range(n)]
    k=p*(p-1)
    for r in range(1,p*p+3):
        m=[m[j[0]] if len(j)==1 else m[j[0]]|m[j[1]] for j in out]
        if r==k+1: assert m[0]!=(1<<n)-1
        if r==k+2: assert m[0]==(1<<n)-1
        if r==p*p+1: assert not m[p] & (1<<(p+1))
    assert all(row==(1<<n)-1 for row in m)
print('Permitted arcs, skip patterns and the even graph exponent through order 64: PASS')
