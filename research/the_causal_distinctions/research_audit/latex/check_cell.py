"""Pure arithmetic controls for the proposed event ledger, with no physical device model."""
from itertools import product
from collections import Counter
from fractions import Fraction as F

def bit(a,b):
    return int(not (a and b))

def planes(a,b):
    low=carry=0
    for k in range(max(a.bit_length(),b.bit_length())):
        a,x=divmod(a,2)
        b,y=divmod(b,2)
        c,s=divmod(x+y,2)
        low+=s<<k
        carry+=c<<(k+1)
    return low,carry

events=Counter(bit(c,d)-bit(a,b) for a,b,c,d in product((0,1),repeat=4))
assert events=={1:3,-1:3,0:10}
for a,b in product(range(256),repeat=2):
    lo,carry=planes(a,b)
    assert lo+carry==a+b
    assert divmod(lo+carry,16)==divmod(a+b,16)
assert planes(19,35)==(48,6)
assert divmod(sum(planes(19,35)),16)==(3,6)
assert planes(2**512-1,1)==(2**512-2,2)
assert sum(planes(2**512-1,1))==2**512
slope=F(69,100)*F(22,10)
arrivals=[20+4+1+slope*c for c in (10,12)]
assert arrivals==[F('40.18'),F('43.216')]
assert max(45,arrivals[0])==max(45,arrivals[1])==45
print('16 input changes, 65536 ordered byte pairs, 512-bit carry, two load cases passed')
