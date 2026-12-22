"""Independent open-interval sweep of the four whole triangles after first contact."""
from fractions import Fraction
from itertools import combinations, product

def supports(x,y,down=False):
    return (x,y,x+y+int(down))

def penetrates(a,b,va,vb):
    # On each of the three normals, open unit intervals must intersect.
    lower,upper=Fraction(0),None
    for i in range(3):
        offset=a[i]-b[i]
        speed=va[i]-vb[i]
        if not speed:
            if abs(offset)>=1:
                return False
            continue
        left,right=sorted(Fraction(sign-offset,speed) for sign in (-1,1))
        lower=max(lower,left)
        upper=right if upper is None else min(upper,right)
    return upper is None or lower<upper

origins=[supports(0,0),supports(1,0),supports(0,1),supports(0,1,True)]
ok=total=0
for d,b,c in product(range(-2,8),range(-2,10),range(-2,10)):
    velocities=[supports(0,0),supports(-4,b),supports(0,c),supports(0,d)]
    collisions=[penetrates(origins[i],origins[j],velocities[i],velocities[j])
                for i,j in combinations(range(4),2)]
    valid=not any(collisions)
    assert valid==(4<=b<=c<=d),(d,b,c,collisions)
    ok+=valid
    total+=1
print(total,ok,total-ok)
