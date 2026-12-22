"""Exact checks for the examples in PlanarRotors.pdf. Python 3.10+, standard library.
The search below uses the graph itself. It does not use the three-colour
transfer matrices or the formula for their traces.
"""
from itertools import combinations
from collections import Counter
from pathlib import Path

def edge(i,j):
    assert i!=j
    return (min(i,j),max(i,j))

def word(n):
    return (0,)*(n-3-n%2)+((1,2,1,1) if n%2 else (1,1,2))

# The base polygon indices are 0,...,2n-1 in cyclic order.
BASE={
6:('010102101021',[(3,5),(2,5),(1,5),(0,5),(11,5),(5,7),(5,8),(5,9),(11,9)]),
7:('01010210201012',[(13,1),(13,2),(13,3),(3,5),(5,7),(3,7),(3,8),(3,9),(13,9),(13,10),(13,11)])}

def stator(n):
    assert n>=6
    seed=6+n%2
    s,edges=BASE[seed]
    # Add n-seed zeros before the old separator 5 by fanning
    # from that separator towards vertex 4.
    r=2*(n-seed)
    f=lambda j: j+(r if j>=5 else 0)
    S=list(map(int,s[:5]+'10'*(n-seed)+s[5:]))
    chords={edge(f(i),f(j)) for i,j in edges}
    chords.update(edge(x,f(5)) for x in range(4,4+r))
    assert len(chords)==2*n-3
    rim={edge(i,(i+1)%(2*n)) for i in range(2*n)}
    assert not rim&chords
    assert all(u<v and (u%2 or v%2) for u,v in chords)
    for (a,b),(c,d) in combinations(chords,2):
        assert not (a<c<b<d or c<a<d<b)
    ears=set(range(2*n))-{v for e in chords for v in e}
    assert all(i%2==0 for i in ears)
    assert tuple(S[::2])==word(n)
    assert all(S[i]!=S[j] for i,j in rim|chords)
    return rim|chords,S

def graphs(n,flip):
    # Indices 0..n-1 are b, n..2n-1 are c, then d, e, and the
    # remaining stator vertices in polygon order.
    b=lambda j:j%n
    c=lambda j:n+j%n
    d=lambda j:2*n+j%n
    e=lambda j:3*n+j%n
    R=set()
    for j in range(n):
        R.update(edge(x,y) for x,y in [
            (b(j),c(j)),(c(j),d(j)),(d(j),e(j)),
            (c(j),b(j+1)),(d(j),b(j+1)),(e(j),d(j+1)),(e(j),e(j+1))])
    rho=lambda i:(i//n)*n+(i+1)%n
    assert len(R)==7*n
    assert {edge(rho(i),rho(j)) for i,j in R}==R
    S,colour=stator(n)
    h=lambda i: 4*n+i//2 if i%2 else b((-1 if flip else 1)*(i//2))
    T={edge(h(i),h(j)) for i,j in S}
    assert all(i<j<4*n for i,j in R)
    assert all(j>=4*n for i,j in T)
    assert len(R|T)==11*n-3
    fixed={h(i):x for i,x in enumerate(colour)}
    return R|T,fixed

def adj(n,edges):
    tab=[set() for _ in range(n)]
    for u,v in edges:
        tab[u].add(v);tab[v].add(u)
    return tab

def connectivity(tab):
    for u,v in combinations(range(len(tab)),2):
        Q=[next(i for i in range(3) if i not in (u,v))]
        done={u,v,Q[0]}
        for i in Q:
            for j in tab[i]-done:Q.append(j);done.add(j)
        assert len(done)==len(tab)

def count(tab,fixed,q,limit=0):
    # Exhaust shared domains recursively, stopping only in the 4-colour test.
    N=len(tab)
    initial=[(1<<q)-1]*N
    for i,x in fixed.items():
        initial[i]=1<<x
    one=None
    def search(D,Q):
        nonlocal one
        while Q:
            i=Q.pop();mask=D[i]
            for j in tab[i]:
                if D[j]&mask:
                    D[j]^=mask
                    if D[j]==0:return 0
                    if not D[j]&(D[j]-1):Q.append(j)
        x=min((i for i in range(N) if D[i]&(D[i]-1)),
              key=lambda i:(D[i].bit_count(),-len(tab[i])),default=None)
        if x is None:
            one=[m.bit_length()-1 for m in D]
            assert all(one[a]!=one[b] for a,A in enumerate(tab) for b in A)
            return 1
        k=0;b=D[x]
        while b:
            m=b&-b;b-=m
            W=D[:];W[x]=m;k+=search(W,[x])
            if limit and k>=limit:break
        return k
    result=search(initial,list(fixed))
    return result,one

def run():
    print('n vertices edges colourings3(original) colourings3(flipped) colourings4_exist(both)')
    out=Path('examples')
    out.mkdir(exist_ok=True)
    for n in range(6,31):
        counts=[]
        for flip in [False,True]:
            E,prescribed=graphs(n,flip)
            G=adj(5*n,E)
            assert min(map(len,G))>=3
            if n<=15:connectivity(G)
            # Up to a permutation of colours the triangulated polygon
            # has a single 3-colouring. For n<=10 also count from scratch.
            t,valid=count(G,prescribed,3)
            if n<=10:assert count(G,{},3)[0]==6*t
            counts.append(6*t)
            assert t==(0 if flip else 2**((n-6)//2))
            u,example=count(G,prescribed,4,1)
            assert u
            if n in (6,7,8,9):
                with (out/('n%02d_%s.txt'%(n,'reflected' if flip else 'direct'))).open('w') as f:
                    print('# index from zero. b, c, d, e, extra polygon vertices',file=f)
                    print('# supplied 4-colouring',*example,file=f)
                    if valid: print('# 3-colouring',*valid,file=f)
                    print(5*n,len(E),file=f)
                    for a,b in sorted(E):print(a,b,file=f)
        print(n,5*n,len(E),*counts,'yes',flush=True)
if __name__=='__main__':run()

