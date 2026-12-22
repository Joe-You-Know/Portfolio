#!/usr/bin/env python3
"""v35: exact public +G boundary-impulse bridge, field secant audit, scalar-lift obstruction.
Public boundary_delta uses known anchors and point equality, no scalar index of target.
Oracle scalar indices are isolated in validation functions.
"""
from pathlib import Path
from collections import defaultdict, Counter
import json, csv, time
from remainder_wall_anchor_v33 import group_plus,qr,inverse,quadratic_nonresidue
ROOT=Path('/mnt/data')
CURVES=json.loads((ROOT/'curves_qday.json').read_text())


def rem(z,a):return qr(z,a)[1]

def ordered_w(d,n,a,b):
    return int(rem(n-2*d,a)<b)

def boundary_anchors(n,a,b):
    """All d in 0,...,n-2 where ordered w changes under +G.
    Impulses are at remainder residues b,b+1 (+1) and 0,1 (-1).
    Endpoint d=n-1 is separately assigned the canonical cycle jump.
    """
    assert a%2==1 and 2<=b<=a-2
    signed={}
    for r,sign in [(0,-1),(1,-1),(b,1),(b+1,1)]:
        low=(-n+2-r)//a-2
        high=(n-r)//a+2
        for k in range(low,high+1):
            z=n-k*a-r
            if z%2:continue
            d=z//2
            if 0<=d<n-1:
                assert rem(n-2*d,a)==r
                assert d not in signed
                signed[d]=sign
    signed[n-1]=ordered_w(0,n,a,b)-ordered_w(n-1,n,a,b)
    return signed

def public_delta(T,anchors,points,p,nu):
    """Public geometric equality reports from four remainder residue walls and endpoint.
    Scalar d never enters this function, nor does an inverse-DLP lookup.
    Field nonresidue norm is zero exactly at coordinate equality.
    """
    if T is None:
        return anchors.get(0,0) # typed neutral-source chart
    s=0
    for j,v in anchors.items():
        if v==0:continue
        A=points[j]
        if A is None:continue
        x,y=T;xx,yy=A
        q0,r0=qr((x-xx)**2-nu*(y-yy)**2,p)
        # 0 or 1 field equality from Euler power -- independent of scalar labels
        eq=1-pow(r0,p-1,p)
        assert eq in (0,1)
        s+=v*eq
    return s

def complementary_secant_delta(T,G,p):
    """The exact integer K from v34, for A=G, with neutral chart exceptions."""
    if T is None:return None
    if T[0]==G[0]:return None
    forward=group_plus(T,G,p)
    backward=group_plus(T,(G[0],rem(-G[1],p)),p)
    if forward is None or backward is None:return None
    x,y=T;u,v=G
    z=(forward[0]-backward[0])*(u-x)**2+4*v*y
    k,r=qr(z,p);assert r==0
    return k

def full_derivative_test(cur,selected):
    t0=time.monotonic()
    p,n=int(cur['prime']),int(cur['subgroup_order'])
    G=tuple(cur['generator_point']);nu=quadratic_nonresidue(p)
    points=[None]*n;by_y=defaultdict(list);T=None
    for d in range(1,n):
        T=group_plus(T,G,p);points[d]=T;by_y[T[1]].append(d)
    assert group_plus(points[-1],G,p) is None
    rows=[];counts=Counter();mismatches=[];example=None
    for y in selected:
        if y not in by_y:continue
        a=abs(p-2*y);t=a//4;b=2*t
        if t==0:continue
        anchors=boundary_anchors(n,a,b)
        actuals=[ordered_w((d+1)%n,n,a,b)-ordered_w(d,n,a,b) for d in range(n)]
        oracle_supp={d:w for d,w in enumerate(actuals) if w}
        if oracle_supp!={j:v for j,v in anchors.items() if v}:
            mismatches.append({'y':y,'kind':'support','actual':len(oracle_supp),'expected':len(anchors)})
        positive=sum(z>0 for z in anchors.values());negative=sum(z<0 for z in anchors.values())
        assert sum(anchors.values())==0
        calls=0;factors=0
        from itertools import islice
        ordered=sorted(anchors)
        stride=max(1,len(ordered)//16)
        check_set=set(ordered[::stride][:16]) | set(by_y[y]) | {k for k in range(1,n, max(1,n//16))}
        for d in sorted(check_set):
            public=public_delta(points[d],anchors,points,p,nu)
            oracle=actuals[d]
            if public!=oracle:
                mismatches.append({'y':y,'d':d,'public':public,'oracle':oracle})
            calls+=1;factors+=len(anchors)
        counts['public_evaluations']+=calls;counts['public_factors']+=factors
        counts['source_boundary_impulses']+=len(anchors)
        counts['positive_impulses']+=positive;counts['negative_impulses']+=negative
        counts['secant_total_terms']+=n-3
        counts['classes']+=1
        # Independently verify exact signed secant producer on all regular edges;
        # verify telescoping of a coordinate function and integer scalar wrap.
        sum_deltax=0;sum_omega=0;nonzero_secant=0;zero_delta=0;secant_nonzero_at_impulse=0
        for d in range(n):
            step=points[(d+1)%n]
            pcur=points[d]
            if d and step:
                sum_deltax+=step[0]-pcur[0]
            omega=int(d+1>=n)
            sum_omega+=omega
            # All source-regular signed secants for the same generator step G
            if pcur and d in oracle_supp and complementary_secant_delta(pcur,G,p) is not None:
                k=complementary_secant_delta(pcur,G,p)
                secant_nonzero_at_impulse+=int(k!=0)
        assert sum_omega==1
        # Include neutral-to-G and -G-to-neutral x-coordinate charts separately:
        full_xsum=sum((points[(d+1)%n][0] if points[(d+1)%n] else 0)-(points[d][0] if points[d] else 0) for d in range(n))
        assert full_xsum==0
        counts['wrap_count_sum']+=sum_omega
        rows.append({'bits':cur['bit_length'],'y':y,'a':a,'t':t,'b':b,'positive_boundary':positive,'negative_boundary':negative,
                     'boundary_count':len(anchors),'public_checks':calls,'public_factors':factors,
                     'secant_K_nonzero_on_boundary':secant_nonzero_at_impulse,
                     'scalar_wrap_count_all_G_edges':sum_omega,'coordinate_integer_telescope':full_xsum,
                     'first_anchors':str(sorted(anchors.items())[:12])})
        if y==G[1]:
            example={'y':y,'a':a,'t':t,'boundary_indices':sorted(anchors.items()),
                     'oracle_source_scalar_labels':by_y[y]}
    return rows,dict(counts),mismatches,example,round(time.monotonic()-t0,3)


def public_weighted_cycle(P,G,p,n,anchor_map,W):
    """Public, exact, O(n)-edge integration of the sparse anchored crossing derivative.
    Uses no scalar of the target P. Known anchors are indexed only while being constructed.
    """
    T=P;weighted=0;events=[]
    for k in range(n):
        coefficient=anchor_map.get(T,0)
        if coefficient:
            weighted+=k*coefficient
            if len(events)<15:events.append({'step':k,'sign':coefficient})
        T=group_plus(T,G,p)
    assert T==P
    q,r=qr(W+weighted,n)
    assert r==0 and q in (0,1)
    return q,weighted,events

def test_public_cycle(cur,y):
    p,n=cur['prime'],cur['subgroup_order'];G=tuple(cur['generator_point'])
    beta={17:14787,18:66893,19:217087}[cur['bit_length']]
    a=abs(p-2*y);b=2*(a//4)
    amps=boundary_anchors(n,a,b)
    P=None;byY={};anchor_map={}
    for d in range(1,n):
        P=group_plus(P,G,p)
        if P[1]==y and y not in byY:byY[y]=P
        if d in amps and amps[d]:anchor_map[P]=amps[d]
    if 0 in amps and amps[0]:anchor_map[None]=amps[0]
    W=sum(ordered_w(d,n,a,b) for d in range(n))
    x,yy=byY[y]
    orbit=[(x,yy),(rem(beta*x,p),yy),(rem(beta*beta*x,p),yy)]
    outs=[]
    for i,P_i in enumerate(orbit):
        wi,weighted,events=public_weighted_cycle(P_i,G,p,n,anchor_map,W)
        outs.append({'endomorphism_root':i,'public_w':wi,'weighted_impulse_moment':weighted,'events':events})
    return {'y':y,'a':a,'b':b,'W':W,'anchor_count':len(anchor_map),'reports':outs,'h_from_public_cycle':sum(q['public_w'] for q in outs)}

def rational_degree_bound(cur):
    p,n=cur['prime'],cur['subgroup_order'];G=tuple(cur['generator_point'])
    a=abs(p-2*G[1]);b=2*(a//4)
    num1=sum(ordered_w(d,n,a,b) for d in range(n));num0=n-num1
    # Nonconstant f:E->P1 that equals binary w at every subgroup P must have degree>=max(num0,num1)
    return {'curve_bits':cur['bit_length'],'fixed_a':a,'w1_count':num1,'w0_count':num0,
            'minimal_nonconstant_rational_map_degree':max(num0,num1)}

def main():
    selected={17:[52834,47678,8080,26560,41948,237,117,32737,32813,32779,11135,5245,5],
              18:[127721,64164,74013],19:[141754,36649,254727]}
    out={'experiments':[],'degree_obstructions':[]};rows=[]
    for cur in CURVES[:3]:
        bits=cur['bit_length']
        r,c,e,ex,sec=full_derivative_test(cur,selected[bits]);rows.extend(r)
        o={'bit_length':bits,'p':cur['prime'],'n':cur['subgroup_order'],'statistics':c,'errors':e,'example':ex,'seconds':sec}
        out['experiments'].append(o)
        out['degree_obstructions'].append(rational_degree_bound(cur))
        print('curve',bits,'classes',c['classes'],'public checks',c['public_evaluations'],'factors',c['public_factors'],'errors',len(e), 'time',sec,flush=True)
    out['public_cycle_witness']=test_public_cycle(CURVES[0],CURVES[0]['generator_point'][1])
    with (ROOT/'neighboring_secant_boundary_bridge_v35_tests.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    (ROOT/'neighboring_secant_boundary_bridge_v35_summary.json').write_text(json.dumps(out,indent=2))
    assert all(not x['errors'] for x in out['experiments'])

if __name__=='__main__':main()
