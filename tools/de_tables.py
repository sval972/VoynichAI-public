"""Tables and residual checks from saved E2429 receipts. No new projections."""
import sys,math
from collections import Counter
from statistics import mean
from pathlib import Path
from fractions import Fraction as X
sys.path.insert(0,str(Path(__file__).resolve().parent))
import de_frame as f
def ci(k):
    p=k/200
    r=1.96*math.sqrt(p*(1-p)/200+1.96**2/(4*200**2))
    d=1+1.96**2/200
    lo,hi=[100*(p+1.96**2/400+h)/d for h in (-r,r)]
    return f'{k} ({max(lo,0):.1f}–{min(hi,100):.1f}%)'
def avg(L):return list(map(mean,zip(*L,strict=True)))
def build():
    g=f.get('gates');B=f.get('mask')
    assert g==dict(allowed=['start'],joint=False)
    text=['# E2429 | Evidence tables','','[Decision](../E2429_DRAWING_EDGES_DECISION.md) · [Lock](../../experiments/E2429_LOCK.md). E is outer edge, G the interruption or its control, I the other certain divisions. Units are ratings on a zero-to-one scale. Intervals on counts are Wilson 95% ranges per 200 simulated panels.','']
    def table(name,h,rows):
        def fmt(x):return f'{x:.5f}' if type(x)==float else str(x)
        text.extend(['## '+name,'','| '+' | '.join(h)+' |','|'+'---|'*len(h)])
        for t in rows:
            assert len(t)==len(h)
            text.append('| '+' | '.join(map(fmt,t))+' |')
        text.append('')
    for w in f.W:
        Z=f.get('control_'+w);t=f.get('result_'+w)['start']
        estimates=[];panels=[];profile=[];ceiling=[];spread=[];buckets=[]
        for s in f.F:
            mod=Z['models'][s]
            for h,v in mod.items():
                assert abs(sum(v['p'])-1)<1e-12 and abs(sum(v['q'])-1)<1e-12
                ceiling.append([s,h,*v['train'],*v['held']])
            print(w,s,'mean train & held',*[round(x,5) for x in avg([v['train']+v['held'] for v in mod.values()])])
            for j,k in enumerate(['interior','edge']):
                a=Z['counts'][s][j];P=Z['panels'][s][j]
                panels.append([s,k,ci(a['correct']),ci(a['wrong']),a['calls'].get('middle',0),a['calls'].get('weak',0),
                               a['stable'].get(k,0),a['stable'].get(('edge','interior')[j],0)])
                exp=avg([v[j] for v in Z['analytic'][s].values()])
                obs=avg([p['main'][1] for p in P])
                estimates.append([s,k,*exp[:3],*obs[:3]])
                for h,v in Z['analytic'][s].items():
                    U=[p['sheets'][h] for p in P]
                    v0=avg([r[1] for r in U])
                    spread.append([s,k,h,*v[j][:3],*v0[:3],sum(r[0]==k for r in U)])
                for label in ('same_side_rows','cuts','refs','letters'):
                    items=sorted((int(a.split('/')[1]),v) for a,v in Z['buckets'][s+'/'+k].items() if a.startswith(label+'/'))
                    assert sum(v[0] for i,v in items)==200*len(f.targets(B,w))
                    buckets.extend([[s,k,label,i,n,*t[:5]] for i,(n,t) in items])
        for k,v in Z['profiles'].items():profile.append([k,ci(v['correct']),ci(v['wrong']),v['stable_correct'],v['stable_wrong']])
        table(w+' pure controls',['Orientation','Source','Correct','Wrong','Between','Weak','Stable correct','Stable wrong'],panels)
        table(w+' paired profiles, end then start',['Source','Correct','Any opposite','Stable correct','Stable opposite at either flank'],profile)
        table(w+' analytic means versus simulation',['Role','Source','Expected E','Expected G','Expected I','Sample E','Sample G','Sample I'],estimates)
        print(w,'maximum aggregate discrepancy',max(abs(a[i]-a[i+3]) for a in estimates for i in [2,3,4]))
        table(w+' per-sheet controls',['Role','Source','Sheet','Expected E','Expected G','Expected I','Sample E','Sample G','Sample I','Correct alone'],spread)
        table(w+' character separation and equal-prior accuracy',['Role','Held','Train TV','Ceiling','Rule','Rating gap','Held TV','Held ceiling','Held rule','Held gap'],ceiling)
        table(w+' reuse across 200 panels',['Sheet','Target slots','R rows','Distinct one-row draws','Row-cut combinations','Ordered pairs used','Max uses of one R row'],[[h,*v] for h,v in Z['reuse'].items()])
        heads=['E','G','I','E−I','G−I','G−E']
        a=t['primary'];A=f.targets(B,w)
        assert all(set(r['v'])=={'start'} for r in f.get('positions')[w])
        summary=[['All',len(A),len(a['sheets']),a['main'][0],*a['main'][1]],
                 ['By row',len(A),len(a['sheets']),'diagnostic',*t['row_weighted']],
                 ['Gathering fit exclusion',len(A),len(a['sheets']),t['whole_gathering']['main'][0],*t['whole_gathering']['main'][1]]]
        summary.extend([[k,x[0],x[1],x[2][0],*x[2][1]] if x else [k,0,0,'unavailable']+['']*6 for k,x in t['conditions'].items()])
        table(w+' following letters',['Panel','Rows','Sheets','Band',*heads],summary)
        table(w+' resampled sheet sensitivity',['Term','50th','1000th','1950th'],[[k,*v] for k,v in zip(heads,t['bootstrap'])])
        table(w+' starting position by omitted unit',['Omitted','Band',*heads],[[k,v[0],*v[1]] for k,v in a['omit'].items()])
        for tag in ['length','sign']:
            rows=[]
            for k in ('123456' if tag=='length' else f.src.s.PLAIN.pattern[1:-2]):
                L=t['parts'].get(tag+'/'+k,[[0,0,0]]*3)
                rows.append([k if tag!='length' or k!='6' else '6+',*[u for n,b,c in L for u in (n,b,c/b if b else '—')],L[1][2]-L[2][2],L[0][2]-L[2][2]])
            for j in range(3):assert abs(sum(r[2+3*j] for r in rows)-1)<1e-10
            assert abs(sum(r[-2] for r in rows)-a['main'][1][4])<1e-10
            table(w+' starting positions by '+tag,['Value','E count','E mass','E mean','G count','G mass','G mean','I count','I mass','I mean','G−I contribution','E−I contribution'],rows)
        table(w+' pooled control slots by source characteristics',['Role','Source','Stratum','Value','Draws',*heads[:5]],buckets)
    geo=f.get('geometry')
    table('Run diagnostics',['View','Frame','Scale','Adjacent','Sheets','Contrast','Incl. rank / 1000','Other ties','Omit min','Omit max','Four-row contrast','− / 0 / +'],[
        [w,k,t,v['qualified_edges'],v['sheets'],float(X(u['value'])),u['inclusive'],u['ties'],min(float(X(x)) for x in u['omit'].values()),max(float(X(x)) for x in u['omit'].values()),float(X(u['quads'])),' / '.join(str(u['signs'].get(a,0)) for a in ['-1','0','1'])]
        for w in f.W for k in ['full','inside','shared'] for v in [geo[w][k]] for t in ['letters','segments'] for u in [v[t]]])
    table('Width uncertainty',['View','Max width','Pair lower','Pair upper','Joint lower','Joint upper','Witness low','Witness high'],
        [[w,b,*[float(X(v)) for v in z['values']]] for w in f.W for b,z in geo[w]['full']['widths'].items()])
    leaf=f.get('leaf')
    table('Invented orientations, probability of at least 20 assignments',['Words','Positive','Copy','Available','Full','Every loss','Simulated every loss / 20000'],
        [[k,p,c,r,f'{float(X(a)):.9f}',f'{float(X(b)):.9f}',m] for k,z in leaf.items() for p,c,r,a,b,m,n in z['law']])
    return '\n'.join(text)
if __name__=='__main__':
    f.safe();f.check('lock');f.check('pins')
    t=build();p=f.D/'tables.md'
    if sys.argv[1:]==['write']:
        with p.open('x',encoding='utf8',newline='\n') as h:h.write(t)
    elif sys.argv[1:]==['check']:assert p.read_text(encoding='utf8')==t
    else:raise ValueError
