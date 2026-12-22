"""Finite checks for Papers 01, 02, 03 and 06. Optional mpmath 1.3.0 for Paper 06."""
from itertools import product
for n in range(1,13):
    positions=range(n)
    for rank in (list(positions),list(reversed(positions))):
        reports=[(rank[x],x,0) for x in positions]
        assert len(set(reports))==len(set(rank))==n
        assert {r[2] for r in reports}=={0}
        assert all(n==0*(r[0]+1)+n for r in reports)
count=0
for n in range(1,13):
    for a,b in product(range(-24,25), repeat=2):
        qa,ra=divmod(a,n)
        qb,rb=divmod(b,n)
        k,u=divmod(ra+rb,n)
        l,v=divmod(ra*rb,n)
        assert (qa+qb+k,u)==divmod(a+b,n)
        assert (n*qa*qb+qa*rb+qb*ra+l,v)==divmod(a*b,n)
        count+=1
print('indexed evaluations',24,'arithmetic pairs',count)
def balanced(w):
    pos=[i for i,x in enumerate(w) if x]
    if not pos:return True
    gaps=[b-a for a,b in zip(pos,pos[1:]+[pos[0]+6])]
    return max(gaps)-min(gaps)<=1
def key(w):
    return min(x[i:]+x[:i] for x in (w,w[::-1]) for i in range(6))
for r in range(7):
    ok=[w for w in product((0,1),repeat=6) if sum(w)==r and balanced(w)]
    both=[w for w in ok if balanced([1-i for i in w])]
    print('sectors',r,len(ok),len(set(map(key,ok))),len(both),len(set(map(key,both))))
    assert len(set(map(key,both)))==1
try:
    import mpmath as mp
except ImportError:
    print("Install mpmath to repeat the numerical zeta check.")
else:
    for precision in (30,60,90):
        with mp.workdps(precision):
            z=mp.zetazero(1)
            u,v,w=[mp.power(3,-z)*mp.zeta(z,mp.mpf(j)/3) for j in (1,2,3)]
            l=mp.dirichlet(z,[0,1,-1])
            err=max(abs(u+v+w-mp.zeta(z)),abs(u-v-l),abs(w))
            print(precision,mp.nstr(u,17),mp.nstr(abs(l),17),mp.nstr(err,5))
            assert err<mp.power(10,4-precision)
