"""Exhaustive finite-state computation at n=6. Standard Python 3."""
from itertools import permutations,product
from collections import deque,Counter
from pathlib import Path
import csv
V=range(6)
def canon(G,A=()):
    return min((tuple(sorted((p[x],p[y])for x,y in G)),
                tuple(sorted((p[x],p[y])for x,y in A)))for p in permutations(V))
def fmt(G):return ' '.join(str(x)+str(y)for x,y in sorted(G))
def exp(G):
    d={(i,i) for i in V}; seen=set()
    while frozenset(d) not in seen:
        if len(d)==36:return len(seen)
        seen.add(frozenset(d));d={(i,k)for i,j in d for v,k in G if v==j}
    return 0
def ok(G): # Directly test every four-letter context with one substitution.
    return sorted((x,y) for x,y in product(V,repeat=2) if (x,y) not in G and
      all(any(all(e in G for e in zip(w,w[1:])) for z in V for w in ((i,z,y,k),(i,x,z,k)))
          for i in V if (i,x) in G for k in V if (y,k) in G))
def reps():
    classes=Counter()
    for line in Path('pass6.txt').read_text().splitlines():
        num,weight=map(int,line.split());G={(i,j) for i,j in product(V,repeat=2) if num>>(6*i+j)&1}
        classes[canon(G)[0]]+=weight
    for g,weight in sorted(classes.items()):
        assert weight==len({tuple(sorted((p[x],p[y])for x,y in g))for p in permutations(V)})
        G=set(g)
        yield G,weight,exp(G),ok(G)
def states(G,H,e):
    # Each key has an H endpoint and the normalized vector of six G costs.
    # Values give a shortest input for this key. Never clip a vector.
    D={ (b,tuple(int(j!=b) for j in V)):str(b) for b in V }
    q=deque(D.keys())
    prev=[[i for i in V if (i,j) in G] for j in V]
    while q:
        x,h=q.popleft()
        v=[min(h[i] for i in s) for s in prev]
        for b in V:
            if (x,b) not in H:continue
            a=tuple(v[j]+int(j!=b) for j in V)
            m=min(a);z=tuple(i-m for i in a)
            assert max(z)<=e
            key=b,z
            if key not in D:
                q.append(key);D[key]=D[x,h]+str(b)
    return D
def rho(w,G):
    d=[0]*6
    for c in w:
        d=[min(d[i] for i in V if (i,j) in G)+(j!=int(c)) for j in V]
    return min(d)
def solve(G,H,e):
    assert e>0
    rev=lambda g:{(y,x) for x,y in g}
    L=states(G,H,e);R=states(rev(G),rev(H),e)
    # For a fixed input endpoint at the cut, coordinatewise larger profiles
    # dominate smaller ones for maximizing g. Use only AFTER BFS is complete.
    def final(D):
        s=[[]for _ in V]
        for x,a in sorted(D,key=lambda k:-sum(k[1])):
            if not any(all(i<=j for i,j in zip(a,b))for b in s[x]):s[x].append(a)
        return [(x,a,D[x,a])for x in V for a in s[x]]
    l=final(L);r=final(R)
    m,u,v=max((min(a[i]+b[j] for i,j in G),u,v[::-1])for x,a,u in l for y,b,v in r if(x,y)in H)
    assert rho(u+v,G)-rho(u,G)-rho(v,G)==m
    return len(L),len(R),m,u+'|'+v
if __name__=='__main__':
    writer=csv.writer(open('tested_pairs6.csv','w',newline=''))
    writer.writerow(['G','H_minus_G','labelings','e','left_states','right_states','M','input'])
    allpairs=Counter(); found=set()
    for G,w,e,F in reps():
        print('G',fmt(G),'w',w,'exponent',e,'eligible',fmt(F),flush=True)
        assert e>0
        for mask in range(1,1<<len(F)):
            A={z for k,z in enumerate(F)if mask>>k&1}
            l,r,m,word=solve(G,G|A,e)
            writer.writerow([fmt(G),fmt(A),w,e,l,r,m,word])
            allpairs[m]+=w
            if m>=12:found.add((m,canon(G,A)))
    print('labeled counts by M among candidates',sorted(allpairs.items()))
    for m,(g,a) in sorted(found):print('M',m,'G',fmt(g),'additional',fmt(a))
    # Only now compare the extrema found with the proposed descriptions.
    T={(0,1),(1,2),(2,3),(3,0),(0,4),(4,5),(5,2)}
    predicted={canon(T,{(4,1),(1,5)}|({(0,5)}if i else set())|({(4,2)}if j else set()))
               for i,j in product(range(2),repeat=2)}
    assert len(predicted)==4 and {z for m,z in found if m==12}==predicted
    assert allpairs[12]==4*720 and allpairs[18]==720
