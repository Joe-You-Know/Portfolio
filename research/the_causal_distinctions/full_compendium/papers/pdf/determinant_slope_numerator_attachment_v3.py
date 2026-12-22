#!/usr/bin/env python3
import json, random, importlib.util
from collections import Counter, defaultdict
from pathlib import Path
BASE='/mnt/data/independent_blind_plpw_audit.py'
OUT_JSON='/mnt/data/determinant_slope_numerator_attachment_v3_audit.json'
OUT_MD='/mnt/data/determinant_slope_numerator_attachment_v3_report.md'
spec=importlib.util.spec_from_file_location('base',BASE); base=importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
p,n=base.p,base.n; Delta=p-n; L=p//Delta

def cqr(x,B):
    assert B>0
    q,r=divmod(x,B)
    if 2*r>B: q+=1; r-=B
    assert x==q*B+r and -B < 2*r <= B
    return q,r

def fs(rows,keyfn,lab=lambda r:r['h0']):
    tab=defaultdict(Counter)
    for r in rows: tab[keyfn(r)][lab(r)]+=1
    mixed={k:v for k,v in tab.items() if len([a for a,c in v.items() if c])>1}
    return {'classes':len(tab),'mixed_fibers':len(mixed),'rows_in_mixed_fibers':sum(sum(v.values()) for v in mixed.values())}

def packet(e):
    X=e.slope*e.slope-e.xo-e.qx*p
    Y=e.slope*(e.x1-e.xo)-(e.yo-e.y1)-e.qy*p
    assert X==2*e.x1 and Y==2*e.y1
    Nraw=3*e.x1*e.x1; a,N=divmod(Nraw,p)
    assert N==e.N
    qraw=e.qlambda+a*e.v
    assert Nraw*e.v==e.slope+qraw*p
    return X,Y,N,a,e.v,e.slope,e.qlambda

def run(count=2000,seed=20261014):
    rng=random.Random(seed); rows=[]; failures=Counter(); source_counts=Counter(); scalar_fail=0; dz=0
    for fid in range(count):
        d=rng.randrange(1,n); Q=base.mul(d,base.G); R=base.blind_route(Q,L); fixture=[]
        for i in range(len(R['ops'])-1):
            if not (R['ops'][i]==2 and R['ops'][i+1]==2): continue
            try:
                X0,Y0,N0,a0,v0,l0,ql0=packet(R['edges'][i])
                X1,Y1,N1,a1,v1,l1,ql1=packet(R['edges'][i+1])
                D=Y1*X0-X1*Y0
                if D==0: dz+=1; continue
                s=1 if D>0 else -1; DB=abs(D)
                AN=N0*Y1-N1*Y0; BN=X0*N1-X1*N0
                Aa=a0*Y1-a1*Y0; Ba=X0*a1-X1*a0
                assert AN*X0+BN*Y0==N0*D and AN*X1+BN*Y1==N1*D
                assert Aa*X0+Ba*Y0==a0*D and Aa*X1+Ba*Y1==a1*D
                # raw frame is exact sum of reduced frame + p*quotient frame
                Araw=AN+p*Aa; Braw=BN+p*Ba
                assert Araw*X0+Braw*Y0==(a0*p+N0)*D
                assert Araw*X1+Braw*Y1==(a1*p+N1)*D
                qAN,rAN=cqr(s*AN,DB); qBN,rBN=cqr(s*BN,DB)
                qAa,rAa=cqr(s*Aa,DB); qBa,rBa=cqr(s*Ba,DB)
                # Cross the two Cramer quotient frames before another QR.
                Zq=qAN*qBa-qBN*qAa
                qZ,rZ=cqr(Zq,252)
                # Full quotient-frame Euclidean first step, denominator chosen by absolute larger? fixed Ba if nonzero.
                if qBa!=0:
                    qE,rE=cqr(qAa,abs(qBa)); e_sign=1 if qBa>0 else -1
                else:
                    qE=0; rE=qAa; e_sign=0
                # Independent slope-cross p-multiple and two QR layers.
                Sq=ql1*l0-ql0*l1
                S=N1*v1*l0-N0*v0*l1
                assert S==p*Sq
                qS1,rS1=cqr(Sq,p)
                qS2,rS2=cqr(qS1,p)
                # Raw slope quotient cross for comparison, but reduce twice before retention.
                qraw0=ql0+a0*v0; qraw1=ql1+a1*v1
                SqRaw=qraw1*l0-qraw0*l1
                qSR1,rSR1=cqr(SqRaw,p)
                qSR2,rSR2=cqr(qSR1,p)
                qSR3,rSR3=cqr(qSR2,p)
                fixture.append({'i':i,'sgnD':s,'qAN':qAN,'qBN':qBN,'qAa':qAa,'qBa':qBa,'qZ252':qZ,'rZ252':rZ,'qE':qE,'rE':rE,'eSign':e_sign,'qS2':qS2,'qSR2':qSR2,'qSR3':qSR3,'a0bits':a0.bit_length(),'a1bits':a1.bit_length()})
            except Exception as ex:
                failures[type(ex).__name__]+=1
        kappas,tags=base.true_carries(d,R['ks'],R['ops'])
        for row in fixture:
            i=row['i']; h0,h1=kappas[i],kappas[i+1]; u0,u1=tags[i][1],tags[i+1][1]
            if 2*u1-4*u0 != -2*h0*n: scalar_fail+=1
            row['h0']=h0; row['h1']=h1; source_counts[f'{h0}{h1}']+=1; rows.append(row)
    report={
      'fixtures':count,'pairs':len(rows),'public_failures':dict(failures),'scalar_failures':scalar_fail,'det_zero':dz,'source_pair_counts':dict(source_counts),
      'exact_identities':{
        'quotient_frame0':'Aa*X0+Ba*Y0=a0*D','quotient_frame1':'Aa*X1+Ba*Y1=a1*D',
        'raw_frame':'Araw=AN+p*Aa, Braw=BN+p*Ba',
        'slope_cross':'N1*v1*lambda0-N0*v0*lambda1=p*(qlambda1*lambda0-qlambda0*lambda1)'},
      'observed':{
        'qAN_range':[min(r['qAN'] for r in rows),max(r['qAN'] for r in rows)],
        'qBN_range':[min(r['qBN'] for r in rows),max(r['qBN'] for r in rows)],
        'qAa_range':[min(r['qAa'] for r in rows),max(r['qAa'] for r in rows)],
        'qBa_range':[min(r['qBa'] for r in rows),max(r['qBa'] for r in rows)],
        'qS2_values':sorted({r['qS2'] for r in rows}),
        'qSR3_values':sorted({r['qSR3'] for r in rows}),
        'qZ252_values':sorted({r['qZ252'] for r in rows}),
        'a_bit_range':[min(min(r['a0bits'],r['a1bits']) for r in rows),max(max(r['a0bits'],r['a1bits']) for r in rows)]},
      'fibers_h0':{
        'N_cramer_pair':fs(rows,lambda r:(r['qAN'],r['qBN'])),
        'a_cramer_pair':fs(rows,lambda r:(r['qAa'],r['qBa'])),
        'both_cramer_pairs':fs(rows,lambda r:(r['qAN'],r['qBN'],r['qAa'],r['qBa'])),
        'crossed_quotient_det_252':fs(rows,lambda r:(r['qZ252'],r['rZ252'])),
        'slope_cross_second':fs(rows,lambda r:r['qS2']),
        'raw_slope_cross_third':fs(rows,lambda r:r['qSR3']),
        'N_cramer_plus_slope2':fs(rows,lambda r:(r['qAN'],r['qBN'],r['qS2'])),
        'N_cramer_plus_raw_slope3':fs(rows,lambda r:(r['qAN'],r['qBN'],r['qSR3'])),
        'both_cramer_plus_slope2':fs(rows,lambda r:(r['qAN'],r['qBN'],r['qAa'],r['qBa'],r['qS2'])),
        'both_cramer_plus_raw_slope3':fs(rows,lambda r:(r['qAN'],r['qBN'],r['qAa'],r['qBa'],r['qSR3'])),
        'euclid_a_first':fs(rows,lambda r:(r['qE'],r['eSign']))},
      'fibers_pair':{
        'both_cramer_plus_slope2':fs(rows,lambda r:(r['qAN'],r['qBN'],r['qAa'],r['qBa'],r['qS2']),lambda r:f"{r['h0']}{r['h1']}")}
    }
    Path(OUT_JSON).write_text(json.dumps(report,indent=2),encoding='utf-8')
    lines=['# Tangent-numerator quotient frame attached to the cross-stage coordinate determinant','',f'Fixtures: {count}',f'Consecutive doubling pairs: {len(rows)}',f'Public failures: {dict(failures) or 0}',f'Scalar audit failures: {scalar_fail}','',
    '## Two exact Cramer frames','',r'Write',r'\[3x_t^2=a_tp+N_t.\]',r'Over the common coordinate determinant \(\mathcal D\), the reduced numerator frame is',r'\[A^N=N_jY_{j+1}-N_{j+1}Y_j,\qquad B^N=X_jN_{j+1}-X_{j+1}N_j,\]',r'and the quotient-producer frame is',r'\[\boxed{A^a=a_jY_{j+1}-a_{j+1}Y_j,\qquad B^a=X_ja_{j+1}-X_{j+1}a_j.}\]',r'with',r'\[\boxed{A^aX_j+B^aY_j=a_j\mathcal D,\qquad A^aX_{j+1}+B^aY_{j+1}=a_{j+1}\mathcal D.}\]',r'The raw tangent frame is therefore exactly',r'\[A^{\rm raw}=A^N+pA^a,\qquad B^{\rm raw}=B^N+pB^a.\]','',
    '## Observed bounded layers','',f"Reduced-N Cramer quotient ranges: qA {report['observed']['qAN_range']}, qB {report['observed']['qBN_range']}.",f"Raw-quotient Cramer ranges: qAa {report['observed']['qAa_range']}, qBa {report['observed']['qBa_range']}.",f"Second p-QR alphabet of the reduced slope-cross quotient: {report['observed']['qS2_values']}.",f"Third p-QR alphabet of the raw slope-cross quotient: {report['observed']['qSR3_values']}.",f"Raw tangent quotient bit range: {report['observed']['a_bit_range']}." ,'',
    '## Fiber audit','',f"Reduced N Cramer pair: {report['fibers_h0']['N_cramer_pair']}",f"Quotient-producer Cramer pair: {report['fibers_h0']['a_cramer_pair']}",f"Both Cramer pairs: {report['fibers_h0']['both_cramer_pairs']}",f"Second reduced-slope symbol alone: {report['fibers_h0']['slope_cross_second']}",
    f"Third raw-slope symbol alone: {report['fibers_h0']['raw_slope_cross_third']}",f"Reduced Cramer + second slope-cross: {report['fibers_h0']['N_cramer_plus_slope2']}",f"Both Cramer frames + second slope-cross: {report['fibers_h0']['both_cramer_plus_slope2']}",'',
    '## Interpretation','', 'This is a genuinely independent tangent-producer attachment. The source-fiber result determines whether it is sufficient by itself or whether the next synchronization must include the curve equation / cubic producer rather than another inverse-derived quantity.']
    Path(OUT_MD).write_text('\n'.join(lines),encoding='utf-8')
    return report
if __name__=='__main__':
    r=run(); print(json.dumps({'fixtures':r['fixtures'],'pairs':r['pairs'],'failures':r['public_failures'],'scalar_failures':r['scalar_failures'],'observed':r['observed'],'fibers_h0':r['fibers_h0']},indent=2))
