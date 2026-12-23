"""E2428 stage entry points. One start per stage or calibration seed."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ue_frame as f,ue_controls as c,ue_joint as joint,ue_audit as audit
from ue_law import *
def receipt(R,T,donors=None):
    return stats(R,grade(R,T,donors))
def diag(R,X):
    out={}
    for name,key in [('length',lambda r:r['n'][-1]),('class',lambda r:r['kind']),('follow',lambda r:r['follow']),
                     ('split',lambda r:r['label']),('controls',lambda r:len(r['ids']))]:
        out[name]={k:stats(R,X,[i for i in X if key(R[i])==k]) for k in sorted({key(R[i]) for i in X})}
    return out
def loc(X):
    result={}
    for role in ['end','body']:
        v=[x for L in X.values() for x in (L[:1] if role=='end' else L[1:])]
        result[role]=dict(slots=len(v),locations=Counter(x['where'] for x in v),
               hits=list(map(sum,zip(*(x['hits'] for x in v)))),classes=Counter(x['kind'] for x in v),
               occurrences=sum((Counter(x['locations']) for x in v),Counter()))
    return result
def preflight(R,w):
    v=queries(R,'suffix')
    assert v==audit.query(R,True)
    z=[len(v),sum(len(u)-1 for u in v.values()),len(group(R,v)),len({q(R[i]) for i in v}),sum(q(R[i])=='q20' for i in v),
         len(queries(R,'length')),len(queries(R,'both'))]
    assert z==dict(IT=[1710,5193,44,15,665,1461,177],ZL=[1338,4064,44,15,535,909,116])[w]
    return z
def analysis(R,w):
    T=queries(R);X=grade(R,T)
    main=stats(R,X)
    ref=evaluation(R,('native',w),199)
    assert ref['base']==main['rates']['S'][-1]
    passed=ref['passed'] and F(main['rates']['D'][-1])>0
    A=[r for r in R if q(r)!='q20']
    B=[r for r in R if all(r['d'])]
    less=receipt(A,queries(A))
    assert less['rates']['S'][-1]==ref['without20'][2]
    L={i:rowmeans(v)[2][0]-rowmeans(v)[2][1] for i,v in X.items()}
    return dict(main=main,less=less,observed=X,passed=passed,disrupt=ref,bootstrap=resample(R,L,w),
         coherent=joint.solve(R,T,X),diagnostics=diag(R,X),locations=loc(X),
         strict=receipt(B,queries(B)),both=receipt(R,queries(R,'both')),length=receipt(R,queries(R,'length')),
         suffix=receipt(R,queries(R,'suffix')),suffix_less=receipt(A,queries(A,'suffix')))
def common(data):
    indexes=[{(r['p'],r['i']):r for r in data[w]} for w in f.W]
    a,b=indexes
    shared=sorted(a.keys()&b.keys())
    counts=Counter(quality_both=len(shared))
    classes=Counter();equal=[];pairs=[];exact=[]
    for k in shared:
        x,y=a[k],b[k]
        assert x['label']==y['label'] and x['h']==y['h']
        if x['kind']!=y['kind']:counts['class']+=1;continue
        if ''.join(x['a'])!=''.join(y['a']):counts['letters']+=1;continue
        equal.append(k)
        if not (x['ids'] and y['ids']):
            counts['neither' if not (x['ids'] or y['ids']) else 'IT_only' if x['ids'] else 'ZL_only']+=1;continue
        l,r=spans(x),spans(y)
        if l[0]!=r[0]:counts['end_span']+=1;continue
        if l!=r:counts['control_span']+=1;continue
        pairs.append(k)
        if x['n']==y['n'] and x['ids']==y['ids']:exact.append(k)
        classes['strict' if all(y['d']) else 'waiver']+=1
    out=dict(counts=counts,classes=classes,shared_rows=len(equal),matched=len(pairs),same_slots=len(exact))
    RR=[[z[k] for k in equal] for z in indexes]
    for name,K in [('matched_offsets',pairs),('all_slots',exact)]:
        out[name]={}
        for w,z,D in zip(f.W,indexes,RR):
            R=[z[k] for k in K];T=queries(R)
            own=receipt(R,T,data[w]);both=receipt(R,T,D)
            audit.verify(R,T,own,data[w]);audit.verify(R,T,both,D)
            out[name][w]=dict(own=own,common=both,classes=Counter(r['kind'] for r in R))
        if K:
            assert out[name]['IT']['common']['rates']['S']==out[name]['ZL']['common']['rates']['S']
    out['residual']=audit.shared(*RR)
    return out
def main():
    f.verify();f.check('pins');f.check('lock')
    tag=sys.argv[1];start=time.monotonic()
    if tag=='batch':
        M=f.get('masked')
        for j in range(*map(int,sys.argv[2:])):
            assert 0<=j<20
            k='trial%02d'%j
            f.stamp(k)
            z=c.trial(M,j);f.put(k,z)
            print(j,round(time.monotonic()-start,1),flush=True)
        return
    f.stamp(tag)
    if tag=='readable':
        t=c.readable();f.put('readable',t);print('invented wrapping complete')
    elif tag=='calibration':
        a=c.calibration([f.get('trial%02d'%i) for i in range(20)])
        f.put(tag,a);print(a)
    elif tag=='target':
        a=f.get('calibration')
        assert a==c.calibration([f.get('trial%02d'%i) for i in range(20)])
        data,loss=f.read(True)
        assert loss==f.get('loss') and {w:[{k:v for k,v in r.items() if k!='a'} for r in R] for w,R in data.items()}==f.get('masked')
        eligibility={w:preflight(data[w],w) for w in f.W}
        f.put('support',eligibility);f.put('rows',data)
        score={}
        for w in f.W:
            score[w]=analysis(data[w],w)
            f.put('sealed_'+w,score[w])
            print(w,'sealed',round(time.monotonic()-start,1),flush=True)
        score['shared']=common(data)
        score['documentary']=all(score[w]['passed'] for w in f.W)
        score['promote']=score['documentary'] and all(v['passed'] for v in a.values())
        f.put('score',score)
        print('receipt complete')
    else:raise ValueError
if __name__=='__main__':main()
