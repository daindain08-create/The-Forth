"""Search for exceptions at even n, fixing only a shortest circuit of length n-2.
The counts are marked templates, NOT isomorphism counts. No journal code is used."""
from itertools import product
from collections import Counter
import sys
def subs(pool):
    l=sorted(pool)
    for mask in range(1,1<<len(l)):
        yield tuple(v for i,v in enumerate(l) if mask>>i&1)
def options(p,starts,deltas):
    for I in starts:
        possible=set.intersection(*[{(x+d)%p for d in deltas}for x in I])
        for J in subs(possible):yield I,J
def templates(p):
    # Represent an exterior excursion by entry/exit sets. Fix 0 among entries
    # to P by rotation, and name the outside edge P->Q when present.
    P=p;Q=p+1
    base={(x,(x+1)%p) for x in range(p)}
    def add(I,U,J):return {(x,U)for x in I}|{(U,y) for y in J}
    I2=[I for I in subs({0,1,p-1}) if 0 in I]
    pq=list(options(p,I2,[1,2]))
    for (I,J),(A,B),i in product(pq,pq,range(p)):
        A=tuple((x+i)%p for x in A); B=tuple((y+i)%p for y in B)
        yield frozenset(base|add(I,P,J)|add(A,Q,B))
    I3=[I for I in subs({0,1,2,p-1,p-2}) if 0 in I]
    for I,B in options(p,I3,[1,2,3]):
        J0=set.intersection(*[{(x+d)%p for d in (1,2)}for x in I])
        A0=set.intersection(*[{(y-d)%p for d in (1,2)}for y in B])
        for J,A in product([()]+list(subs(J0)),[()]+list(subs(A0))):
            yield frozenset(base|add(I,P,J)|add(A,Q,B)|{(P,Q)})
def adj(n,G):
    r=[0]*n
    for x,y in G:r[x]|=1<<y
    return r
def mul(A,B):
    C=[]
    for m in A:
        r=0
        while m:
            b=m&-m;r|=B[b.bit_length()-1];m-=b
        C.append(r)
    return C
def power(A,t):
    R=[1<<x for x in range(len(A))]
    while t:
        if t&1:R=mul(R,A)
        t//=2
        if t:A=mul(A,A)
    return R
def transpose(A):
    B=[0]*len(A)
    for i,m in enumerate(A):
        while m:
            b=m&-m;B[b.bit_length()-1]|=1<<i;m-=b
    return B
def extras(G):
    n=len(G);V=range(n);G2=mul(G,G);R=transpose(G);R2=transpose(G2)
    return [(x,y) for x in V for y in V if not (G[x]>>y&1)
            and (not(R[x]&~R2[y]) or not(G[y]&~G2[x]))]
def legalcut(G,H,c):
    # A legal right word Y of c vertices needs a missing column for EVERY
    # position at time c+h. From the last matched x the first Y is H-accessible
    # in h+1 steps, but the last is G-inaccessible in c+h steps.
    n=len(G);allbits=(1<<n)-1
    P=power(G,c+1);new=[a&~b for a,b in zip(H,G)];S=mul(new,new)
    for h in range(1,n*n+1):
        ok=allbits
        for r in P:ok&=r
        if ok==allbits:return False
        C=[0 if (ok>>x&1) else r&~ok for x,r in enumerate(G)]
        paths=power(C,c-1)
        if not any(paths):return False
        unbridgeable=[s&~r for s,r in zip(S,power(G,h+1))]
        if any(m&~r for m,r in zip(mul(unbridgeable,paths),P)):return True
        P=mul(P,G);S=mul(new,mul(H,H)) if h==1 else mul(S,H)
    raise AssertionError('primitive power failed')
def topair(n,G,F):
    # Recover the two branches just from adjacency, without fixing the
    # original shortest cycle or guessing the correspondence.
    P=n-2;Q=n-1
    u,=[v for v,r in enumerate(G) if r.bit_count()==2]
    R=transpose(G);w,=[v for v,r in enumerate(R) if r.bit_count()==2]
    find=lambda a:[i for i in range(n)if a>>i&1]
    m={u:0,w:2}
    a,b=sorted(find(G[u]),key=lambda x:not(G[x]>>w&1))
    z,=find(G[b]);m[a]=1;m[b]=P;m[z]=Q
    k=w
    for j in range(3,P):k,=find(G[k]);m[k]=j
    assert len(m)==n
    assert {(m[x],m[y]) for x in m for y in find(G[x])}=={(i,(i+1)%P) for i in range(P)}|{(0,P),(P,Q),(Q,2)}
    out={(m[x],m[y])for x,y in F}
    assert {(P,1),(1,Q)}<=out<= {(P,1),(1,Q),(0,Q),(P,2)}, (n,out)
    return int((0,Q)in out)+2*int((P,2)in out)
def witness(p):
    # Plain Hamming DP, with unnormalized costs and no pruning.
    c=p*(p-1);D=[0,p,p+1]+list(range(2,p));V=range(p+2)
    X=[D[i%(p+1)]for i in range(c)];Y=[D[(i+2)%(p+1)]for i in range(c)]
    T={(i,(i+1)%p)for i in range(p)}|{(0,p),(p,p+1),(p+1,2)}
    assert set(zip(X+[1]+Y,X[1:]+[1]+Y))<=T|{(p,1),(1,p+1)}
    def cost(w):
        d=[0]*len(V)
        for x in w:
            e=[len(w)+1]*len(V)
            for i,j in T:e[j]=min(e[j],d[i]+(j!=x))
            d=e
        return min(d)
    assert (cost(X+[1]),cost(Y),cost(X+[1]+Y))==(1,0,c+1)
def run(p):
    n=p+2;c=p*(p-1);stats=Counter();ids=set()
    for edges in set(templates(p)):
        stats['marked']+=1;g=adj(n,edges)
        # There is a p-circuit, girth >= p. For even p, primitivity is
        # equivalent to existence of a closed walk of length p+1.
        if not any((a>>x)&1 for x,a in enumerate(power(g,p+1))):continue
        stats['primitive']+=1;F=extras(g)
        if not F:continue
        stats['eligible']+=1
        full=adj(n,set(edges)|set(F))
        if not legalcut(g,full,c) or not legalcut(transpose(g),transpose(full),c):continue
        stats['both']+=1
        for part in subs(F):
            stats['Htests']+=1;h=adj(n,set(edges)|set(part))
            if legalcut(g,h,c) and legalcut(transpose(g),transpose(h),c):
                stats['pass']+=1
                ids.add(topair(n,g,part))
    assert ids==set(range(4))
    witness(p)
    print(n,c,*(stats[k] for k in ['marked','primitive','eligible','both','Htests','pass']),len(ids),sep=',',flush=True)
if __name__=='__main__':
    print('n,c,marked,primitive,eligible,pass_both_at_Hmax,Htests,pass,paired_classes')
    for n in range(6,int(sys.argv[1] if len(sys.argv)>1 else 40)+1,2):run(n-2)
