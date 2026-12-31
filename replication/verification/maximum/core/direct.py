"""Checks for explicit witnesses. Integer arithmetic, no third party packages."""
from pathlib import Path
import csv,sys
root=Path(sys.argv[1])
def save(name,header,rows):
 with (root/(name+'.csv')).open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
def dist(w,pred):
 v=[0]*len(pred)
 for x in w:v=[(x!=j)+(v[r[0]] if len(r)==1 else min(v[i]for i in r)) for j,r in enumerate(pred)]
 return min(v)
def pred(g,n):return [sorted(a for a,b in g if b==j)for j in range(n)]
def extra(g,n):
 # Brute-force the two inner sites of a 4-letter input by precomputing which endpoints can be linked.
 p=pred(g,n);s=pred({(b,a) for a,b in g},n)
 return {(a,b) for a in range(n)for b in range(n)if (a,b)not in g
   if all(any((z,b)in g for z in s[x])or any((a,z)in g for z in p[y])
      for x in p[a]for y in s[b])}
def check(n):
 B=n*(n-3);h=B+1
 g={(i,(i+1)%n)for i in range(n)}|{(0,2)}
 assert extra(g,n)=={(1,3),(n-1,1)}
 assert extra(g|{(1,3)},n)==set()
 t=list(range(3,n))+([0]+list(range(2,n)))*(n-3)
 w=t+[1]+t;p=pred(g,n)
 assert [(x,y)for x,y in zip(w,w[1:])if(x,y)not in g]==[(n-1,1),(1,3)]
 # Fast exact-length reachability with arbitrary-precision bit vectors.
 ways=[1<<i for i in range(n)];full=(1<<n)-1
 for k in range(1,h+3):
  a=[ways[(i+1)%n]for i in range(n)];a[0]|=ways[2];ways=a
  if k<=B:
   assert not (ways[1]>>t[k-1]&1)
   assert not (ways[t[B-k]]>>1&1)
  if k==h:
   assert {(x,y) for x in range(n)for y in range(n)if not(ways[x]>>y&1)}=={(i,i)for i in range(n)}|{(1,0),(2,1)}
  if k==h+1:assert ways[0]==full-2 and all(ways[x]&4 for x in range(n)if x!=1)
 assert ways[0]==full
 a,b,c,d,e=[dist(z,p) for z in (t,t+[1],[1]+t,w,w[:-1])]
 assert (a,b,c,d)==(0,1,1,h) and len(t)==B
 # A legal continuation shifts the cut B-1 positions to the right into a clean window.
 right=t+([0]+list(range(2,n)))*n
 assert all((x,y)in g for x,y in zip(right,right[1:]))
 r=t+[1]+right[:B-1]
 assert dist(r,p)==B and dist(t+[1]+right,p)==h
 return [n,B,len(w),a,b,c,d,d-b-a,d-c-a,e,1]
def divergence(m):
 g={(0,0),(0,1),(1,2),(2,2)};p=pred(g,3)
 assert {(2,1),(1,0)}<=extra(g,3)
 u=[2]*m+[1];v=[0]*m
 a,b,d=[dist(w,p) for w in (u,v,u+v)]
 assert (a,b,d)==(1,0,m+1)
 return m,len(u+v),a,b,d,d-a-b
def small(n):
 g={(0,0),(0,1),(1,0)} if n==2 else {(0,1),(0,2),(1,2),(2,0)}
 h=g|extra(g,n);p=pred(g,n)
 words=[(j,) for j in range(n)]
 for k in range(2,6):
  words=[w+(y,)for w in words for x,y in sorted(h)if x==w[-1]]
  win=[(''.join(str(t)for t in w),j)for w in words for j in range(1,k)if dist(w,p)-dist(w[:j],p)-dist(w[j:],p)==n-1]
  if win:
   assert win==([('11',1)]if n==2 else [('12101',2),('12101',3)])
   return n,n-1,k,win[0][0],'/'.join(str(j)for w,j in win)
 raise AssertionError(n)
save('small','n maxgap length word cuts',[small(n) for n in (2,3)])
save('infinite','m length left right whole gap',[divergence(m) for m in (1,2,3,4,5,10,50,100,1000)])
save('direct','n B length T T1 oneT whole gap_T1_cut gap_T_cut delete_last_cost shifted_gap',[check(n) for n in range(4,65)])
def cases(n):
 g={(i,(i+1)%n)for i in range(n)}|{(0,2)}
 h=g|{(1,3),(n-1,1)}
 g2={(x,z)for x,y in g for v,z in g if y==v}
 triple=sorted((x,y,z)for x,y in h for v,z in h if y==v and (x,z)not in g2)
 assert set(triple)=={(1,3,4%n),(n-2,n-1,1),(n-1,1,3)}|({(1,3,1)}if n==4 else set())
 if n==4:assert all(e in g for e in [(0,2),(2,3),(3,0),(0,2)])
 return [n,len(triple),' | '.join(' '.join(map(str,a))for a in triple)]
save('triples','n count triples',[cases(n)for n in range(4,65)])
