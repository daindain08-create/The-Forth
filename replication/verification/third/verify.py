"""Independent checks of the one-arc change. Python 3.10+; no network."""
from collections import deque
from itertools import product
import sys

def graph(n):
    p=n-2
    T={(i,(i+1)%p) for i in range(p)}|{(0,p),(p,p+1),(p+1,2)}
    d={(0,p+1)}
    return T,T|d,T|d|{(p,1),(1,p+1)}

def legal(w,G):
    return all(e in G for e in zip(w,w[1:]))

def local(n,G,H):
    assert G < H
    for x,y in H-G:
        for i,j in product(range(n),repeat=2):
            if (i,x) in G and (y,j) in G:
                assert any(legal((i,b,y,j),G) or legal((i,x,b,j),G) for b in range(n))

def costs(n,G,w):
    v=[0]*n
    for ch in w:
        b=[len(w)+1]*n
        for a,y in G:
            b[y]=min(b[y],v[a]+(ch!=y))
        v=b
    return min(v)

def exponent(n,G):
    incoming=[[i for i,j in G if j==k] for k in range(n)]
    prev=[1<<x for x in range(n)]
    for t in range(1,n*n+2):
        new=[]
        for A in incoming:
            r=0
            for x in A:r|=prev[x]
            new.append(r)
        if min(new)==(1<<n)-1:
            return t,[(x,y) for x,y in product(range(n),repeat=2) if not prev[y]>>x&1]
        prev=new
    raise ValueError('not primitive')

def exact(n,G,H):
    # With the right side legal, the suffix minimum is always zero. Every
    # excess is bounded above by such an excess at another input/cut.
    # Generate all left cost states. For legal right inputs a larger vector
    # stays larger under every admissible prepending, with no normalization.
    V=range(n)
    pred=[tuple(i for i in V if (i,j) in G) for j in V]
    succ=[tuple(i for i in V if (j,i) in G) for j in V]
    inputs=[tuple(i for i in V if (j,i) in H) for j in V]
    L=[set() for _ in V]; R=[set() for _ in V]
    def init(x):return tuple(int(x!=z) for z in V)
    q=deque()
    for x in V:
        R[x].add(init(x));q.append((x,init(x)))
    ge=lambda u,v:all(i>=j for i,j in zip(u,v))
    while q:
        x,r=q.popleft()
        if r not in R[x]:continue
        b=[min(r[j] for j in J) for J in succ]
        for y in pred[x]:
            a=tuple(t+(y!=z) for z,t in enumerate(b))
            assert a[y]==0
            if any(ge(u,a) for u in R[y]):continue
            R[y]={u for u in R[y] if not ge(a,u)}
            R[y].add(a);q.append((y,a))
    for x in V:
        L[x].add(init(x));q.append((x,init(x)))
    best=0
    while q:
        x,r=q.popleft()
        b=[min(r[i] for i in I) for I in pred]
        for y in inputs[x]:
            for s in R[y]:
                for u,v in zip(b,s):
                    if u+v<=best:break
                else:best=min(t+d for t,d in zip(b,s))
            v=[t+(y!=z) for z,t in enumerate(b)]
            lo=min(v);a=tuple(t-lo for t in v)
            if a not in L[y]:
                L[y].add(a);q.append((y,a))
    return best,sum(map(len,L)),sum(map(len,R))

def witness(n):
    p=n-2;c=p*(p-1);m=c-1
    T,G,H=graph(n)
    local(n,G,H);local(n,T,H)
    cycle=[0,p,p+1]+list(range(2,p))
    X=[cycle[(i+1)%(p+1)] for i in range(m)]
    Y=[cycle[(i+2)%(p+1)] for i in range(m)]
    u=X+[1]
    assert len(u+Y)==2*c-1 and X[-1]==p and Y[-1]==p+1
    assert legal(u+Y,H) and not legal(u,G) and legal(Y,G)
    cost=tuple(costs(n,G,w) for w in (u,Y,u+Y))
    assert cost==(1,0,c)
    e1,hole=exponent(n,T);e2,_=exponent(n,G)
    assert e1==p*p+2 and hole==[(p,p+1)]
    return (n,c,2*c-1,*cost,c-1,e1,e2)

if __name__=='__main__':
    if not __debug__:sys.exit('Run without -O')
    if '--full' in sys.argv:
        print('n,G,M,left_states,right_maximal')
        for n in [6,8]:
            T,G,H=graph(n)
            for name,g,shift in [('T',T,0),('T+d',G,1)]:
                m,l,r=exact(n,g,H)
                print(n,name,m,l,r,sep=',',flush=True)
                assert m==(n-2)*(n-3)-shift
    else:
        print('n,c,length,left_cost,right_cost,total_cost,g,exp_T,exp_T_plus_d')
        for n in range(6,66,2):print(*witness(n),sep=',')
