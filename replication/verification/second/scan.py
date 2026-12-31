from state import *
from itertools import permutations
def shortest(n,G):
    d=[[0 if i==j else n+1 for j in range(n)] for i in range(n)]
    for i,j in G:d[i][j]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):d[i][j]=min(d[i][j],d[i][k]+d[k][j])
    return d
def grow(n,s):
    # Attach directed ears to a fixed s-cycle. New vertices are named in order of discovery.
    seen=set()
    def more(G,h):
        if G in seen:return
        seen.add(G)
        d=shortest(h,G)
        if h<n:
            for k in range(1,n-h+1):
                for a in range(h):
                    for b in range(h):
                        if d[b][a]+k+1>=s:
                            P=[a]+list(range(h,h+k))+[b]
                            yield from more(G|frozenset(zip(P,P[1:])),h+k)
        else:
            yield G
            for a in range(n):
                for b in range(n):
                    if a!=b and (a,b) not in G and d[b][a]+1>=s:
                        yield from more(G|{(a,b)},h)
    yield from more(frozenset(cycle(s)),s)
def canon(n,s,G):
    # position the initial cycle at each s-cycle once per starting vertex.
    def dfs(P):
        if len(P)==s:
            if (P[-1],P[0]) in G:
                for rest in permutations(set(range(n))-set(P)):
                    order={v:i for i,v in enumerate(P+list(rest))}
                    yield tuple(sorted((order[i],order[j]) for i,j in G))
        else:
            for y in range(n):
                if y not in P and (P[-1],y) in G:yield from dfs(P+[y])
    return min(min(dfs([x]),default=((n,n),)) for x in range(n))
def name(G):
    return ' '.join(str(a)+str(b) for a,b in sorted(G))
def group(n,s,low):
    pool={}
    for G in grow(n,s):
        e=exponent(n,G)
        if e>=low:
            c=canon(n,s,G)
            pool[c]=e
    return pool
