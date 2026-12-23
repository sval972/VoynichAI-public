"""Check E2427 saved gates and build the numeric appendix. No corpus connection."""
import sys,json
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import groupby,combinations
from statistics import median
D=Path(__file__).resolve().parents[1]/'reports/rc'
def load(k):return json.loads((D/(k+'.json')).read_bytes())
def check():
    a=load('answers');rows=load('frame');s=load('score');z=load('conflicts')
    g=load('gc');t=load('ancestry')['planning']
    cal=load('calibration')
    calls=Counter()
    for j in range(100):
        for k,v in load('sim%03d'%j).items():
            ok=(5*F(v['main']['values'][0])>=1 and v['wins']>=95 and v['main']['confirmed']>=20
                and v['checks']['other'] and len(v['minimum'])==3 and min(map(F,v['minimum'].values()))>0)
            assert ok==v['passed']==all(v['checks'].values())
            calls[k]+=int(ok)
    for k,v in cal.items():
        assert v['calls']==calls[k] and v['passed']==(calls[k]>=80 if k=='transfer' else calls[k]<=5)
    site=[];bags=defaultdict(list)
    for j,r in enumerate(rows):
        for i in range(4,len(r['text'])-3):
            key=r['text'][i-4:i+4]
            bags[key].append(len(site))
            site.append((j,i,r['sheet'],int(i in r['cuts']),key))
    Y=a['Z']
    edges=set();tab=Counter();counts=Counter();m=0;degree=Counter();members=set()
    extension=Counter();joint=Counter()
    for key,L in bags.items():
        pairs=[]
        for i,j in combinations(L,2):
            if site[i][2]==site[j][2] or site[i][3]==site[j][3]:continue
            if not site[i][3]:i,j=j,i
            pairs.append((i,j))
            tab[Y[i],Y[j]]+=1
            degree.update((i,j))
            x,y=site[i],site[j]
            u=rows[x[0]]['text'];v=rows[y[0]]['text']
            shape=[]
            for p,q in [(u[:x[1]-4][::-1],v[:y[1]-4][::-1]),(u[x[1]+4:],v[y[1]+4:])]:
                n=0
                while n<min(len(p),len(q)) and p[n]==q[n]:n+=1
                shape.extend([n,('diff','IT1','IT0','both')[int(n==len(p))+2*int(n==len(q))]])
            extension[tuple(shape)]+=1
            if (Y[i],Y[j])==(1,0):
                edges.add(tuple(sorted((x[0],y[0]))))
                joint[key]+=1
        if pairs:
            members.update(L)
            for i,j in pairs:
                counts[i]+=F(1,len(pairs))
                counts[j]-=F(1,len(pairs))
        ids=[i for i in L if Y[i]==site[i][3]]
        P=sum(Y[i] for i in ids)
        m+=min(P,len(ids)-P,len(ids)-max(Counter(site[i][2] for i in ids).values(),default=0))
    assert dict(extension)=={tuple(v[:4]):v[4] for v in s['extension']}
    assert len(joint)==s['table']['main']['confirmed']==z['cross'][0]
    assert [[tab[i,j] for j in (1,0,-1)] for i in (1,0,-1)]==s['table']['main']['table']
    assert m==z['site'][0]
    low,high,A=z['certificate']['row_cover']
    assert low==high==len(set(A))==z['certificate']['line']['n'] and all(set(A).intersection(k) for k in edges)
    # Reconstruct the cap curve with each label once using signed degrees.
    base=sum(w for i,w in counts.items() if Y[i]==1)
    w=sorted(v for i,v in counts.items() if Y[i]<0)
    assert len(s['curve'])==len(w)+1
    for r,(l,h) in enumerate(s['curve']):
        assert F(l)*151==base+sum(x for x in w[:r] if x<0)
        assert F(h)*151==base+sum(x for x in w[len(w)-r:] if x>0)
    lo=F(s['curve'][-1][0])
    assert s['passed']==(5*lo>=1 and len(joint)>=20 and s['reference']['wins']>=950
      and F(s['table']['six']['values'][0])>0 and len(s['drop'])==89 and all(F(v['values'][0])>0 for v in s['drop'].values()))
    pack=g['certificate']
    lines=set();hs=set()
    for e,(i,j) in zip(pack['match'],pack['sites'],strict=True):
        x,y=site[i],site[j]
        assert sorted([x[0],y[0]])==e and x[2]!=y[2] and x[3]==1 and y[3]==0 and x[4]==y[4]
        hs.update([x[2],y[2]]);lines.update(e)
    assert len(lines)==2*pack['n'] and g['results'][2:]==[pack['n'],len(hs),len({h.split('-')[0] for h in hs})]
    assert g['passes']==(g['results'][0]>=20 and pack['n']>=20 and len(hs)>=10 and g['results'][4]>=4
       and min(x[2] for x in g['drop'].values())>=10)
    assert t['pairs']==pack['n'] and t['sheets']==len(hs)
    # Independent three-outcome recurrence for the planning illustration.
    for p,q,ref in zip([F(1,2),F(17,25),F(43,59)],[F(1,2),F(8,25),F(16,41)],t['exact'],strict=True):
        def walk(u,v):
            d={(0,0):1}
            for _ in range(pack['n']):
                h=Counter()
                for (a,b),mass in d.items():
                    h[a+1,b]+=mass*u;h[a,b+1]+=mass*v;h[a,b]+=mass*(1-u-v)
                d=h
            return d
        D0=walk(p*(1-q),q*(1-p))
        assert sum(D0.values())==1
        from math import comb
        out=sum(v for (a,b),v in D0.items() if 20*sum(comb(a+b,j) for j in range(a,a+b+1))<=2**(a+b))
        assert abs(float(out)-ref)<1e-12
    print('Checks passed. Sites on selected strings, incident, uncertain IT space/join, nonincident, exposure splits')
    print(len(members),len(degree),Counter(site[i][3] for i in degree if Y[i]==-1),len(members-set(degree)),
          Counter(r['split'] for r in rows))
    return s,g,t
def build(s,g,t):
    a=['# E2427 | Numeric appendix','', 'Generated from saved receipts by [rc_tables.py](../../tools/rc_tables.py). See the [decision](../E2427_REPEATED_DIVISIONS_DECISION.md).','']
    def table(labels,data):
        a.extend(['| '+' | '.join(labels)+' |','|'+'---|'*len(labels)])
        for row in data:a.append('| '+' | '.join(str(v) for v in row)+' |')
        a.append('')
    a+=['## Effect of allowing up to r doubtful sites to be spaces','',
        'Start at 51957/70970. Each row gives a constant exact increment per additional permission, in the stated inclusive range. The last point is the unrestricted bound.','']
    for i,name in enumerate(('Lower','Upper')):
        vals=[F(x[i]) for x in s['curve']]
        j=0;slopes=[]
        for d,L in groupby(b-a for a,b in zip(vals,vals[1:])):
            k=j+len(list(L));slopes.append([str(j+1)+'–'+str(k),d,vals[k]]);j=k
        table(['r',name+' increment','Value at end'],slopes)
    a+=['## Context beyond the original eight letters','',
        'Counts cover each of the 530 comparisons once. Left and right give additional identical letters. IT1 or IT0 means that row ended first on that side, both means both ended, diff means observed disagreement. Line ends censor comparison.','']
    table(['Left','Stop','Right','Stop','Pairs'],s['extension'])
    a+=['## Single deletions','',
        'Lower-bound movement splits into reweighting the retained strings at original scores (lost strings) and recomputing the pairs within those retained (changed pairs). The middle-pair keys are numbered in saved order.','']
    def deletions():
        for j,(k,v) in enumerate(s['drop'].items()):
            if k.startswith('middle/'):k='middle/'+str(j+1-sum(t.startswith('gathering/') for t in s['drop']))
            yield [k,v['strings'],v['sites'],v['pairs'],v['confirmed'],v['within']]+['%.6f'%F(x) for x in v['values'][:2]+[v['composition_delta'],v['within_delta']]]
    table(['Omitted','Strings','Sites','Pairs','Confirmed strings','Changed strings','Lower','Upper','Lost strings Δ','Changed pairs Δ'],deletions())
    a+=['## GC, separators erased in SQL','',
        'Sheets and gatherings represented by the computed maximum line matching. Other optima can differ in coverage.','']
    table(['Omitted','Strings','Pairs','Line-disjoint maximum','Sheets','Gatherings'],[['None']+g['results']]+[[k]+v for k,v in g['drop'].items()])
    a+=['## Invented third judgments','',
        '2,000 panels each. The last two fields in the condition are site abstention and whole-sheet loss. Pairs and discordances are means, empty counts panels with no usable pair. Shared means a common random draw per sheet for following IT.','']
    table(['Condition','Calls','Pairs','Discordances','Empty'],[[k]+v for k,v in t['stress'].items()])
    return '\n'.join(a)
if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):raise RuntimeError
    text=build(*check())
    if sys.argv[1:]==['write']:
        with (D/'tables.md').open('x',encoding='utf8',newline='\n') as h:h.write(text)
    elif sys.argv[1:]==['check']:assert (D/'tables.md').read_text(encoding='utf8')==text
    else:raise ValueError
