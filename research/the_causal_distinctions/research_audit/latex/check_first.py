"""Exact support windows and independent rational polygon clipping."""
from fractions import Fraction as F
from collections import Counter
from itertools import product
def tri(x,y,d):
    if d:return [(x+1,y+1),(x,y+1),(x+1,y)]
    return [(x,y),(x+1,y),(x,y+1)]
def cross(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
def area(a,b):
    for p,q in zip(a,a[1:]+a[:1]):
        new=[]
        for v,w in zip(b,b[1:]+b[:1]):
            c,e=cross(p,q,v),cross(p,q,w)
            if c>=0:new.append(v)
            if (c<0)!=(e<0):
                new.append(tuple(i+F(c,c-e)*(j-i) for i,j in zip(v,w)))
        b=new
    return abs(sum(cross((0,0),p,q) for p,q in zip(b,b[1:]+b[:1])))/F(2)
def window(gaps):
    lo,hi=F(0),F(1)
    for a,v in gaps:
        if not v:
            if abs(a)>1:return
        else:
            l,r=sorted((F(-1-a,v),F(1-a,v)))
            lo=max(lo,l)
            hi=min(hi,r)
    if hi>=lo:return lo,hi
counts=Counter()
ends=Counter()
for d,e in product((0,1),repeat=2):
    a=tri(0,0,d)
    for x,y,u,v in product(range(-3,4),repeat=4):
        if u==v==0:continue
        gaps=[(x,u),(y,v),(x+y+e-d,u+v)]
        times=window(gaps)
        if not times or times[0]==0:
            counts['other']+=1
            continue
        lo,hi=times
        mid=(lo+hi)/2
        def at(t):return area(a,tri(x+t*u,y+t*v,e))
        assert at(lo/2)==at(lo)==0
        strict=all(abs(b+mid*w)<1 for b,w in gaps)
        assert strict==(at(mid)>0)
        if lo==hi==1:
            slopes=[(b+w)*w for b,w in gaps if abs(b+w)==1]
            ends['exit' if max(slopes)>0 else 'slide' if max(slopes)==0 else 'enter']+=1
        counts['isolated' if lo==hi else 'penetrating' if strict else 'sliding']+=1
assert counts==dict(other=8214,isolated=566,penetrating=520,sliding=108)
print(counts)

assert ends==dict(exit=204,slide=80,enter=198)
print(ends)
