"""Direct Hamming comparison. All choices of left optimum count separately."""
from itertools import permutations
from functools import lru_cache
if not __debug__: raise RuntimeError('assertions required')
G="01 12 23 30 02".split()
H=G+["13","31"]
def words(E,L):
    W=list("0123")
    for _ in range(L-1):
        W=[u+e[1] for u in W for e in E if u[-1]==e[0]]
    return sorted(W)
@lru_cache(None)
def best(u):
    scores={w:sum(x!=y for x,y in zip(u,w)) for w in words(G,len(u))}
    b=min(scores.values())
    return b,[w for w in scores if scores[w]==b]
def reach(E,a,b,l):
    return [y for y in words(E,l+1) if y[0]==a and y[-1]==b]
def rename(E,p):
    return sum(1<<(4*p[int(a)]+p[int(b)]) for a,b in E)
orbit={(rename(G,p),rename(H,p)) for p in permutations(range(4))}
assert len(orbit)==24 and (4742,23174) in orbit
print("W4 orbit size",len(orbit),"contains (4742,23174)")
for w in ['0131','302','0131302','302313023']:
    print(w,best(w))
assert best("0131")== (2,["0123","0230"])
assert best("302")[0]==0 and best("0131302")[0]==4
assert reach(G,'3','2',3)==['3012'] and not reach(G,'0','2',3)
assert not reach(H,'2','3',2)
assert '01313' in reach(H,'0','3',4) and not reach(G,'0','3',4)
assert '13130' in reach(H,'1','0',4) and not reach(G,'1','0',4)
print("Endpoint checks in G^3, H^2, H^4 and G^4 passed")
hits=[]
for t in range(2,8):
    count=0
    for w in words(H,t):
        for p in range(1,t):
            u,v=w[:p],w[p:]
            if best(v)[0]:continue
            count+=1
            g=best(w)[0]-best(u)[0]
            for k in range(2,g+1):
                assert k<=min(len(u)-best(u)[0],len(v))
                for x in best(u)[1]:
                    assert x[-1]!=u[-1]
                    for i in range(1,k+1):
                        assert not reach(G,x[-k+i-1],v[i-1],k)
                        if i<k: assert not reach(G,x[-k+i-1],v[i],k+1)
                    if k<len(v) and reach(G,x[-1],v[k],k+1):
                        hits.append((u,v,x,k))
    print(t,"cuts with legal right",count,"cumulative failures if i=k",len(hits))
print("failures (left,right,left_optimum,k)", hits)
assert hits==[('0131','302','0123',2)]
