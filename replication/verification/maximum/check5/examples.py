"""Finite tests for the proof objections, using direct finite-length reachability."""
from itertools import permutations
from math import comb
def pairs(t):
    return set(zip(t,t[1:]))
def ways(n,G,s,limit):
    cur={s}; yield cur
    for _ in range(limit):
        cur={b for a,b in G if a in cur}
        yield cur
def reaches(n,G,steps):
    return {(x,y) for x in range(n) for y in list(ways(n,G,x,steps))[-1]}
def options(n,G):
    T=reaches(n,G,2)
    return {(a,b) for a in range(n) for b in range(n) if (a,b) not in G and
            (all((c,b) in T for c,x in G if x==a) or all((a,c) in T for x,c in G if x==b))}
def cost(n,G,w):
    d=[0]*n
    for a in w:
        d=[(a!=j)+min(d[i] for i,k in G if k==j) for j in range(n)]
    return min(d)
def cycles(n,G):
    return {p for i in range(1,n+1) for p in permutations(range(n),i) if p[0]==min(p) and pairs(p+(p[0],))<=G}
def dist(n,G,x,y):
    return next(d for d,r in enumerate(ways(n,G,x,n-1)) if y in r)
def W(n):
    return {(x,(x+1)%n) for x in range(n)}|{(0,2)}
def test4():
    G={(0,1),(1,0),(0,2),(2,3),(3,0)}
    loops=cycles(4,G)
    U={v for v in range(4) if {len(p) for p in loops if v in p}=={2,3}}
    assert U=={0}
    assert (0,3) in options(4,G)
    assert dist(4,G,2,0)==dist(4,G,0,3)==2
    R=reaches(4,G,5)
    assert all((0,y) in R and (y,0) in R for y in range(4))
    assert (2,3) not in R
    print('two-leg test: U=0, d(2,0)+d(0,3)=4>3, all length-5 pairs incident to 0 present, (2,3) absent')
    G=W(4)
    dual=G|{(1,3)}
    assert {len(p) for p in cycles(4,dual)}=={len(p) for p in cycles(4,G)}=={3,4}
    assert not options(4,dual)
    assert options(4,G)=={(1,3),(3,1)}
    print('same cycle lengths: W4 options=2, W4+13 options=0')
    for a,b,d in [(1,3,1),(3,1,1),(1,1,2),(3,3,2),(1,3,3),(3,1,3)]:
        assert (a,b) not in reaches(4,G,d)
    for t in range(1,41):
        w=([1,3]*t)[:t]
        assert cost(4,G,w)==(3*t)//4
    w=[3,0,2,3,1,3,0,2,3]
    assert [cost(4,G,w[:4]),cost(4,G,w[4:]),cost(4,G,w)]==[0,1,5]
    print('W4: alternating worst-case words checked t=1..40, 3023|13023 costs 0,1,5')
def testW(n):
    G=W(n);B=n*(n-3);h=B+1
    assert options(n,G)=={(1,3),(n-1,1)}
    allpairs={(i,j)for i in range(n) for j in range(n)}
    T,U,V=[reaches(n,G,h+r)for r in range(3)]
    assert allpairs-T=={(i,i)for i in range(n)}|{(1,0),(2,1)}
    assert {j for i,j in U if i==0}==set(range(n))-{1}
    assert all((i,2) in U for i in range(n) if i!=1)
    assert all((0,i) in V for i in range(n))
    assert (n-1)*n-(n-1)-n==h
    Q=list(range(3,n))+([0]+list(range(2,n)))*(n-3)
    word=Q+[1]+Q
    assert len(Q)==B
    assert pairs(word)<=G|options(n,G)
    for i in (B,B+1):
        assert cost(n,G,word)-cost(n,G,word[:i])-cost(n,G,word[i:])==B
    print('W',n,'table OK, B',B,'F',h,'length',len(word))
if __name__=='__main__':
    assert __debug__
    assert sum((-1)**i*comb(5,i)*(2**(5-i)-1)**5 for i in range(6))==24997921
    test4()
    for n in range(4,17):testW(n)
