from itertools import product
def capacity(s):
    return 1+6*s*(s+1)
checks=0
for active in range(1,5):
    for sign,phase,shift in product((-1,1),range(3),range(4*active)):
        images={0}
        checks+=1
        for n in range(2,122):
            s=next(s for s in range(1,5) if n<=capacity(s))
            base=capacity(s-1)+1
            j,k=divmod(n-base,3)
            e,f,a=(sign,phase,shift) if s==active else (1,0,0)
            h,o=divmod(j+a,4*s)
            q,b=divmod(f+e*k,3)
            images.add((s,o,b))
            inv_h,j2=divmod(o-a,4*s)
            inv_q,k2=divmod(e*(b-f),3)
            assert base+3*j2+k2==n
            checks+=1
        assert len(images)==121
assert checks==29040
print(checks)
