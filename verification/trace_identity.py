from itertools import product
def run():
 class P(dict):
    def __init__(self,z):
        if isinstance(z,int): z={(0,)*6:z}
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
        for (r,u),(s,v) in product(a.items(),P(b).items()):
            f=tuple(i+j for i,j in zip(r,s));d[f]=d.get(f,0)+u*v
        return P(d)
    __rmul__=__mul__
    def __pow__(a,n):
        assert n>=0
        r=P(1)
        for _ in range(n):r=r*a
        return r
 q,x,y,z,d,e=(P({tuple(int(i==j) for j in range(6)):1})for i in range(6))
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
 D2=(q-2)**2*y*(d-e)*(2*x+y)*(x*z*(d+e)+(2*x+y)*d*e-y*z**2)
 X,Y,Z=[delta(m,q,x,y,z,d,e) for m in range(3)]
 assert not X and not Y and Z==D2
 print("The initial traces D_0, D_1 and D_2 agree in Z[q,x,y,z,d,e].")
if __name__=="__main__":
 run()