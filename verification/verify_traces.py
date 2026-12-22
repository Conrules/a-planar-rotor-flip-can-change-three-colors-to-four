"""Exact polynomial arithmetic for the transfer lemma in PlanarRotors.pdf.
Standard library only. Coefficients in Z[q,t]."""
from itertools import product
class P(dict):
    def __init__(self,z):
        if isinstance(z,int): z={(0,0):z}
        super().__init__({k:v for k,v in z.items() if v})
    def __add__(a,b):
        d=dict(a)
        for m,c in P(b).items():d[m]=d.get(m,0)+c
        return P(d)
    __radd__=__add__
    def __neg__(a):return P({k:-v for k,v in a.items()})
    def __sub__(a,b):return a+(-b)
    def __rsub__(a,b):return b+(-a)
    def __mul__(a,b):
        d={}
        for ((i,j),u),((k,l),v) in product(a.items(),P(b).items()):
            e=i+k,j+l;d[e]=d.get(e,0)+u*v
        return P(d)
    __rmul__=__mul__
    def __pow__(a,n):
        assert n>=0
        r=P(1)
        for _ in range(n):r=r*a
        return r
q=P({(1,0):1});t=P({(0,1):1})
def trace(A):return sum(A[i][i] for i in range(4))
def dot(A,B):return [[sum(x*y for x,y in zip(row,col)) for col in zip(*B)] for row in A]

def delta(m,q,x,y,z,d,e):
    r=range(4)
    mult=[1,1,1,q-3]
    def step(a,b):
        return [[(mult[j]-int(i==j))*(
            (x+y*int(a in (i,j))) if a==b else
            (z+d*int(a in (i,j))+e*int(b in (i,j))))
            for j in r] for i in r]
    def suffix(S):
        A=[[P(int(i==j)) for j in r] for i in r]
        for _ in range(m): A=dot(A,step(0,0))
        for a,b in zip(S,S[1:]):A=dot(A,step(a,b))
        return trace(A)
    return suffix([0,1,1,2,0])-suffix([0,2,1,1,0])

def check(label,q,x,y,z,d,e,D2):
    D=[delta(m,q,x,y,z,d,e) for m in range(7)]
    assert not D[0] and not D[1]
    assert D[2]==D2,(D[2],D2)
    A=x*(q-2);B=(x+y)**2*(q-1)
    for m in range(3,len(D)):
        assert D[m]==(A-x)*D[m-1]+(B+A*x)*D[m-2]+(B*x)*D[m-3]
    print(label,'D0, D1, D2 and the recurrence through D6 agree symbolically.')
    print('D2 terms ((power of q, power of t), coefficient):',sorted(D[2].items()))

if __name__=='__main__':
    check('Weighted family',q,1,t,0,1,-1,-2*t*(t+2)**2*(q-2)**2)
    check('Ordinary rotor with q=t+3',t+3,t,1,t*t+1,-1,t,
          (t+1)**3*(1+4*t+7*t**2+7*t**3+2*t**4))

