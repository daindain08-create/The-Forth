"""Checks for The Forth Gap01. Python >=3.9, standard library, no input files beyond source."""
from state import *
from scan import group, name, canon
import sys,csv,subprocess,tempfile,pathlib,hashlib
def save(filename,table):
    with open(filename,'w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(table)
    print(filename,len(table)-1,hashlib.sha256(pathlib.Path(filename).read_bytes()).hexdigest(),flush=True)
def second(n):
    p=n-2
    if n%2==0:
        G=cycle(p)|{(0,p),(p,p+1),(p+1,2)}
        D={(p,1),(1,p+1)}
        Q=[0,p,p+1]+list(range(2,p))
        a=Q*(p-2)+Q[:2]
        b=(Q[2:]+Q[:2])*(p-2)+Q[2:4]
        return G,D,a+[1],b
    G=cycle(n,[0,1],3)
    D={(n-1,2),(2,5%n)}
    a=list(range(4,n))+([0]+list(range(3,n)))*(p-1)
    b=[(z+1)%n for z in a]
    return G,D,a+[2],b
def best(n):
    G=cycle(n,[0])
    D={(n-1,1),(1,3)}
    T=list(range(3,n))+([0]+list(range(2,n)))*(n-3)
    return G,D,T+[1],T
def costs(n,G,w):
    d=[0]*n
    out=[0]
    for b in w:
        e=[10**7]*n
        for x,y in G:e[y]=min(e[y],d[x]+(b!=y))
        d=e
        out.append(min(d))
    return out
def legal(w,G):return all(x in G for x in zip(w,w[1:]))
def witness():
    rows=[('n','case','L','R','whole','gap','size_left','size_right','K1','G_exponent')]
    for n in range(5,51):
        p=n-2
        for fn in [best,second,None]:
            if fn is None:
                if n%2==0 or n<7:continue
                G=cycle(n,[0],3);D={(3,2)}
                l=[i%n for i in range(p*p)];r=[(i+2)%n for i in range(p*p)]
                expect=p*p;label='without_K'
            else:
                G,D,l,r=fn(n); label=fn.__name__
                expect=n*(n-3) if fn is best else (p*p-2 if n%2 else p*(p-1))
            assert legal(l+r,G|D)
            kp=D<=set(allowed(n,G))
            assert kp==(fn is not None)
            a=costs(n,G,l)[-1]; b=costs(n,G,r); c=costs(n,G,l+r)
            assert (a,b[-1],c[-1]-a-b[-1])==(int(kp),0,expect)
            assert {c[len(l)+j]-a-b[j] for j in range(1,len(r)+1)}>=set(range(1,expect+1))
            rows.append((n,label,a,b[-1],c[-1],expect,len(l),len(r),int(kp),exponent(n,G)))
    save('witness.csv',rows)
def survives(n,G,r):
    Q=list(powers(n,G))
    a,b=Q[r:r+2]
    alive={(x,y) for x in range(n) for y in range(n) if not(a[x]>>y&1)}
    for _ in range(r-1):
        alive={(u,v) for x,u in G for y,v in G if (x,y) in alive and not(b[x]>>v&1) and not(a[u]>>v&1)}
        if not alive:return False
    return True
def girth():
    rows=[('n','s','e','G','possible_arcs','joint_obstruction','fullrow_hits_all_cycles','column_hits_all_cycles')]
    def hits(n,G,t):
        powers_t=list(powers(n,G))[t]
        a={i for i,r in enumerate(powers_t) if r!=(1<<n)-1}
        for _ in range(n):a={x for x,y in G if x in a and y in a}
        return int(not a)
    for n in range(5,11):
        p=n-2; r=(p*p-1 if n%2 else p*(p-1)+1)
        pool=group(n,p,1)
        cases={canon(n,p,cycle(n,J,3)):str(J) for J in [(0,),(0,2),(0,1,2)]} if n%2 else {}
        kept=set(); nextlevel=set()
        for key,e in sorted(pool.items()):
            G=set(key); D=allowed(n,G)
            fail=survives(n,G,r)
            if n in (7,9) and survives(n,G,r-1):nextlevel.add(key)
            h=hits(n,G,r+1); j=hits(n,{(b,a) for a,b in G},r+1)
            if fail:
                kept.add(key)
                assert key in cases
                assert len(D)=={'(0,)':2,'(0, 2)':1,'(0, 1, 2)':0}[cases[key]]
            if n%2==0:assert h and j
            rows.append((n,p,e,name(G),name(D),int(fail),h,j))
        assert kept==set(cases)
        if n in (7,9):assert nextlevel==kept|{canon(n,p,cycle(n,[0,1],3))}
    save('girth.csv',rows)
def profiles():
    rows=[('n','case','M','states','G','extra','u','v')]
    for n in range(5,9):
        p=n-2
        for fn in ([best,second] if n<8 else [second]):
            G,D,l,r=fn(n)
            m,size,a,b=exact(n,G,G|D)
            assert m==len(r)
            rows.append((n,fn.__name__,m,size,name(G),name(D),''.join(map(str,a)),''.join(map(str,b))))
        if n%2:
            G=cycle(n,[0,1],3)
            for J in [(0,),(0,2)]:
                G0=cycle(n,J,3); D0=set(allowed(n,G0))
                m,size,a,b=exact(n,G0,G0|D0)
                assert m==1
                rows.append((n,'obstruction_only',m,size,name(G0),name(D0),''.join(map(str,a)),''.join(map(str,b))))
            for edge in allowed(n,G):
                m,size,a,b=exact(n,G,G|{edge})
                assert m==1
                rows.append((n,'one_extra',m,size,name(G),name([edge]),''.join(map(str,a)),''.join(map(str,b))))
    save('states.csv',rows)
def six():
    with tempfile.TemporaryDirectory() as d:
        exe=str(pathlib.Path(d)/'check6')
        subprocess.run(['g++','-std=c++17','-O3','six.cpp','-o',exe],check=True)
        data=subprocess.check_output([exe])
        pathlib.Path('six.csv').write_bytes(data)
        print('six.csv',hashlib.sha256(data).hexdigest(),flush=True)
def heavy():
    # Optional, does not change reference CSV files. Millions of Python states.
    for n in (8,9):
        G,D,l,r=best(n)
        m,size,_,_=exact(n,G,G|D)
        assert m==len(r)
        print(n,'best',m,size,flush=True)
    for J in ((0,),(0,1),(0,2)):
        G=cycle(9,J,3)
        m,size,_,_=exact(9,G,G|set(allowed(9,G)))
        assert m==(47 if J==(0,1) else 1)
        print(9,J,m,size,flush=True)
if __name__=='__main__':
    if 'heavy' in sys.argv[1:]:heavy()
    for f in [six,witness,girth,profiles]:
        if len(sys.argv)==1 or f.__name__ in sys.argv[1:]:f()
