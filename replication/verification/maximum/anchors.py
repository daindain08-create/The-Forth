# Independent oracle: longest chain of matched positions, exact-length graph powers.
def test(n):
 G={(i,(i+1)%n) for i in range(n)}|{(0,2)}
 H=G|{(n-1,1),(1,3)}
 B=n*(n-3); L=2*B+1
 Gout=[tuple(b for a,b in G if i==a) for i in range(n)]
 Hout=[tuple(b for a,b in H if i==a) for i in range(n)]
 P=[[1<<i for i in range(n)]]
 for _ in range(L):
  P.append([sum(1<<k for k in range(n) if any(P[-1][j]>>k&1 for j in Gout[i])) for i in range(n)])
 W=[(i,) for i in range(n)]
 found=[]; words=cuts=window=0
 for t in range(2,L+1):
  W=[w+(x,) for w in W for x in Hout[w[-1]]]
  words+=len(W)
  for w in W:
   a=[0]*t;b=[0]*t;pre=[0]*t;suf=[0]*t
   for j in range(t):
    x=w[j];a[j]=1+max((a[i] for i in range(j) if P[j-i][w[i]]>>x&1),default=0)
    pre[j]=max(a[j],pre[j-1] if j else 0)
   for i in range(t-1,-1,-1):
    b[i]=1+max((b[j] for j in range(i+1,t) if P[j-i][w[i]]>>w[j]&1),default=0)
    suf[i]=max(b[i],suf[i+1] if i<t-1 else 0)
   for p in range(1,t):
    g=pre[p-1]+suf[p]-pre[-1]; cuts+=1
    if g==B:found.append((''.join(map(str,w)),p))
    assert g<=B
    if p>=B and t-p>=B and all(e in G for e in zip(w[p-B:p+B],w[p-B+1:p+B])):
     window+=1;assert g==0
 print(n,words,cuts,window,found)
if __name__=='__main__':
 for n in [4,5]:test(n)
