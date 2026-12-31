"""A fifth pair at the same value once the one-change hypothesis is removed."""
from exact import solve,exp
from stress import power,adj
def check(p):
    c=p*(p-1);n=p+2
    T={(i,(i+1)%p) for i in range(p)}|{(0,p),(p,p+1),(p+1,2)}
    X=list(range(1,p))+[0]; Y=X[1:]+[1]
    X*=p-1;Y*=p-1
    assert set(zip(X,X[1:]))<=T and set(zip(Y,Y[1:]))<=T
    assert (X[-1],Y[0])==(0,2)
    v=[0]*n
    for z in X+Y:
        m=[2*c+1]*n
        for a,b in T:m[b]=min(m[b],v[a]+int(b!=z))
        v=m
    assert min(v)==c
    g=adj(n,T);P=power(g,c+1);R=power(g,c+2)
    assert [x for x in range(n)if not(P[x]>>2&1)]==[p]
    assert [y for y in range(n)if not(P[0]>>y&1)]==[p+1]
    assert all(r>>2&1 for r in R) and R[0]==(1<<n)-1
    assert not (power(g,c-p)[p+1]>>(p+1)&1)
    if n==6:
        u,w,maxcost,word=solve(T,T|{(0,2)},exp(T))
        assert maxcost==c
        print('n6 exact all lengths',u,w,maxcost,word)
for n in range(6,65,2):check(n-2)
print('Even n=6..64. Witness costs and the two missing entries verified.')
