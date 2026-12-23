"""Read-only checks on saved local evidence. No source extraction or fitting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rf_summary import render
from rf_tables import renderA
from rf_common import *
def geometry():
    for w,R in get('maskA').items():
        V=get('room')[w]['result']
        for b in [1,1.5,2]:
            for j,ref in enumerate(['before','after']):
                openings=[];pairs=0;indep=0
                for r in R:
                    if r['before'] is None:continue
                    n,m=r[ref];left=[];right=[]
                    for v in r['sites'][0]:
                        prefix=v['L'];spaces=v['seg']
                        if 2*n>2+2*b*prefix+spaces:left.append(v)
                        if 2*prefix>2+2*b*n+m:right.append(v)
                    valid=[(x,y) for x in left for y in right if x['seg']<y['seg']]
                    if valid:
                        assert len(valid)==len(left)*len(right)
                        openings.append(r);pairs+=len(valid);indep+=min(len(left),len(right))
                assert V[str(b)+' all'][j+1]==[pairs,indep,len(openings),len({x['p'] for x in openings}),len({x['h'] for x in openings}),len({q(x['h']) for x in openings})]
def studyA():
    for k in ['scopeA','lockA','preA']:check(k)
    geometry()
    assert get('auditAreal')['ok'] and get('auditAcal')['ok']
    assert get('gateA')==gates({w:get('calA'+w) for w in W},2,40)
    assert (D/'A.md').read_text(encoding='utf8')==renderA()
    for w,z in get('outA').items():
        assert len(z['forms'])==sum(len(t) for r in get('maskA')[w] for t in r['sites'])
        assert abs(z['letters']['p']+z['letters']['f']-z['gain'])<1e-10
        assert abs(sum(z['letters'].values()))<1e-10
        for k in ['sheet','gathering']:
            a,b=z[k+'_flip']
            assert b==2**sum(t.startswith(k+' ') for t in z['omit'])
            assert a>=1
        assert z['ok']==(z['gain']>=.1 and z['sheet_flip'][0]*20<=z['sheet_flip'][1] and min(v for k,v in z['omit'].items() if not k.startswith('opening'))>0)
def losses(R,y,Z,V):
    fit=Z['main_fit']
    h={r['h'] for r in R}
    groups=defaultdict(list)
    for i,r in enumerate(R):
        for k in ['all',r['label'],r['h'],q(r['h']),'break' if y[i] else 'inside',
                  'positive N' if r['values']['N'] else 'zero N']:
            groups[k].append(i)
        if r['strict']:groups['strict'].append(i)
        if r['values']['a']>=r['values']['b']:groups['nonshort'].append(i)
        if q(r['h'])!='q20':groups['outside'].append(i)
    groups['mixed']=[i for t in h if len({y[j] for j in groups[t]})>1 for i in groups[t]]
    def compare(ids,model,receipt):
        counts=Counter(R[i]['h'] for i in ids)
        assert receipt[:3]==[len(ids),sum(y[i] for i in ids),len(counts)]
        for j,k in enumerate(['base','added']):
            ll=0
            for i in ids:
                ll+=math.log2(1+math.exp((1-2*y[i])*model[k][i]))/counts[R[i]['h']]
            assert abs(ll/len(counts)-receipt[3+j])<1e-10
        assert abs(receipt[3]-receipt[4]-receipt[5])<1e-10
    for k,ids in groups.items():
        if ids:compare(ids,fit,V['stats'][k])
    for k,t in V['hand'].items():
        ids=[i for i,r in enumerate(R) if r['d']==k]
        if t['result']:compare(ids,Z['hand_fit'],t['result'])
        else:assert t['unknown']=='unsupported'
    assert abs(sum(t['main_contribution'] for t in V['hand'].values())-Z['main'])<1e-10
    assert abs(sum(t['weight'] for t in V['hand'].values())-1)<1e-10
def studyB():
    for k in ['scopeB','lockB','preB']:check(k)
    assert get('auditB')['ok']
    assert (D/'B.md').read_text(encoding='utf8')==render()
    assert get('gateB')==gates({w:[get('sim'+w+str(i)) for i in range(20)] for w in W},2,20)
    M=get('maskB');Y=get('outcomes');T=get('supplement')
    labels={w:{(r['p'],r['n']):t for r,t in zip(M[w],Y[w])} for w in W}
    both=defaultdict(float);base=0
    for w in W:
        Z=get('outB'+w);y=Y[w];R=M[w]
        losses(R,y,Z,T[w])
        assert Z['ok']==(Z['main']>=.01 and Z['outside']>0 and min(Z['omit'].values())>0 and Z['movable']>0 and max(k for v,k in Z['draws'])>0 and Z['tail']<=10)
        P=T[w]['probabilities'];H=Counter(x['h'] for x in R)
        adj={};s0=0
        fit=Z['main_fit']
        # Difference between the two possible gains is the log odds difference.
        for i,r in enumerate(R):
            k=r['p'],r['n'];d=len(H)*H[r['h']]*math.log(2)
            b,a=fit['base'][i],fit['added'][i]
            diff=(a-b)/d
            term=(math.log1p(math.exp(b))-math.log1p(math.exp(a)))/d
            if len({v.get(k,y[i]) for v in labels.values()})==2:
                both[k]+=diff/2;adj[k]=diff
            else:term+=diff*y[i]
            s0+=term
        base+=s0/2
        assert len(adj)==len(T[w]['discord'])
        for j,fn in enumerate([min,max]):
            assert abs(T[w]['bounds'][j]-s0-sum(fn(0,x) for x in adj.values()))<1e-10
        pages=group(range(len(R)),lambda i:R[i]['p'])
        for h,A in T[w]['rank'].items():
            for p,V in A.items():
                ids=pages[p];n=sum(y[i] for i in ids)
                for t,z in zip(V,[[-r['values']['a'] for r in R],fit['base'],fit['added']]):
                    hit=cut=0
                    for i in ids:
                        if not y[i]:continue
                        higher=sum(z[k]>z[i] for k in ids);equal=sum(z[k]==z[i] for k in ids)
                        cut+=min(1,max(0,(n-higher)/equal))
                        hit+=sum((int(z[k]<=z[i])+int(z[k]<z[i]))/2 for k in ids if not y[k])
                    assert [hit,n*(len(ids)-n),n]==[t[0],t[1],t[3]] and abs(cut-t[2])<1e-10
    for j,fn in enumerate([min,max]):assert abs(T['joint'][j]-base-sum(fn(0,x) for x in both.values()))<1e-10
if __name__=='__main__':
    safe();studyA()
    if sys.argv[1]=='both':studyB()
    print('Verified',sys.argv[1])
