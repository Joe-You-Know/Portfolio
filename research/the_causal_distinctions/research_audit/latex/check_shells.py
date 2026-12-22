"""Count incidence directly, without a rank or perimeter formula to generate faces."""
from collections import defaultdict, Counter

def at(v):
    x,y=v
    neighbors=[(x+1,y),(x,y+1),(x-1,y+1),(x-1,y),(x,y-1),(x+1,y-1)]
    return {frozenset((v,a,b)) for a,b in zip(neighbors,neighbors[1:]+neighbors[:1])}
seed=frozenset(((0,0),(1,0),(0,1)))
region={seed}
for h in range(21):
    vertices=set().union(*region)
    boundary=set().union(*(at(v) for v in vertices))-region
    links=defaultdict(Counter)
    for f in region:
        for t in set().union(*(at(v) for v in f)) & boundary:
            links[t][len(t & f)]+=1
    counts=Counter((c[2],c[1]) for c in links.values())
    expected={(1,0):3,(0,1):9} if h==0 else (
        {(0,2):12,(0,3):3,(1,2):3,(1,3):6} if h==1 else
        {(0,2):12,(0,3):6*h-3,(1,3):12,(1,4):6*h-9})
    assert counts==expected,(h,counts)
    assert len(boundary)==12*(h+1)
    region.update(boundary)
print("All shell histograms through h=20 passed.")
# Rooted edge additions. Reject an isolated contact with the opposite vertex.
regions={frozenset([seed])}
for size in range(1,7):
    counts=Counter()
    children=set()
    for region in regions:
        old=set().union(*region)
        for t in set().union(*(at(v) for v in old))-region:
            edges=[f&t for f in region if len(f&t)==2]
            if not edges or set().union(*edges)!=t&old or len(edges)>2:
                continue
            counts[len(edges)]+=1
            children.add(region|{t})
    assert sum(counts.values())==[3,12,45,168,615,2160][size-1],counts
    assert counts[2]==[0,0,0,0,15,90][size-1]
    print(size,len(regions),counts)
    regions=children
