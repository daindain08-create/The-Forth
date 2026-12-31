"""Exact M for primitive G. Walk symbols are vertices, every cost is integral."""
from collections import deque
def powers(n,G):
    row=[sum(1<<b for a,b in G if a==x) for x in range(n)]
    p=[1<<x for x in range(n)]
    yield p
    for _ in range((n-1)**2+1):
        r=[]
        for a in p:
            c=0
            while a:
                j=a&-a; a-=j; c |= row[j.bit_length()-1]
            r.append(c)
        yield r
        p=r
def exponent(n,G):
    for t,p in enumerate(powers(n,G)):
        if min(p)==(1<<n)-1: return t
    return 0
def allowed(n,G):
    V=range(n)
    P={(i,k) for i,j in G for l,k in G if j==l}
    return sorted((a,b) for a in V for b in V if (a,b) not in G and
                    (all((x,b) in P for x,y in G if y==a) or all((a,y) in P for x,y in G if x==b)))
def cost(n,G,w):
    d=[0]*n
    for z in w:
        d=[min(d[a] for a,b in G if b==y)+(y!=z) for y in range(n)]
    return min(d)
def cycle(n,j=(),step=2):
    return {(i,(i+1)%n) for i in range(n)}|{(i,(i+step)%n) for i in j}
def exact(n,G,H):
    """Reach normalized DP states then maximize weight of one H arc plus a legal suffix."""
    e=exponent(n,G)
    assert e and G<=H
    V=range(n)
    pred=[sorted(a for a,b in G if b==x) for x in V]
    succ=[sorted(b for a,b in H if a==x) for x in V]
    nodes=[(x,tuple(int(y!=x) for y in V)) for x in V]
    ids={p:i for i,p in enumerate(nodes)}
    start=[-1]*n
    out=[]; back=[[] for _ in V]
    for i,(a,d) in enumerate(nodes):
        b0=[min(d[x] for x in pr) for pr in pred]
        out.append([])
        for b in succ[a]:
            v=[c+(y!=b) for y,c in enumerate(b0)]
            inc=min(v)
            assert inc in (0,1) and max(v)-inc<=e
            key=(b,tuple(c-inc for c in v))
            if key not in ids:
                ids[key]=len(nodes); nodes.append(key); start.append(i); back.append([])
            t=ids[key]
            out[i].append((t,inc))
            if (a,b) in G: back[t].append((i,inc))
    q=deque(range(len(nodes))); val=[0]*len(nodes); nex=[-1]*len(nodes)
    while q:
        t=q.popleft()
        for i,z in back[t]:
            if val[i]<val[t]+z:
                val[i]=val[t]+z; nex[i]=t; q.append(i)
                assert val[i]<=e
    m,i,t=max((z+val[t],i,t) for i,row in enumerate(out) for t,z in row)
    l=[];r=[]
    while i>=0: l.append(nodes[i][0]); i=start[i]
    l.reverse()
    while t>=0: r.append(nodes[t][0]); t=nex[t]; assert len(r)<=len(nodes)
    assert all(ab in H for ab in zip(l+r,(l+r)[1:])) and cost(n,G,r)==0
    assert cost(n,G,l+r)-cost(n,G,l)==m
    return m,len(nodes),l,r
