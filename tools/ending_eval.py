"""Numeric forecast evaluation, analytic sensitivity and artificial answers."""
import sys,random,bisect
from pathlib import Path
from collections import defaultdict,Counter
from math import log2,fsum
from statistics import fmean,pvariance
from itertools import accumulate
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ending_laws as m

def groupbykey(events):
    by=defaultdict(list)
    for i,p in enumerate(events):by[p[-1]].append(i)
    assert sorted(by)==list(range(len(by)))
    return by

def alternatives(d):
    # Control distributions differ only on the union of donor supports.
    r=defaultdict(list)
    move={}
    original=m.votes(d['D'],d['b'])
    for family in 'TA':
        flips=[]
        changed=[]
        for mask in d['shuffle'][family]:
            v=m.votes(d['D'],mask)
            assert v.keys()==original.keys()
            tv=.25*fsum(abs(v[k]-original[k]) for k in v)
            for k in v:r[k].append(log2(2*d['q'][k]/(v[k]+d['F'][k])))
            flips.append((mask^d['b']).bit_count())
            changed.append(int(tv>1e-12))
        move[family]=(flips,changed)
    return dict(r),move

def screen(means,low):
    # Arrays hold q minus p, q minus F, then q minus each control.
    assert len(means)==200
    wins=[sum(v>1e-12 for v in means[i:i+99]) for i in (2,101)]
    ties=[sum(abs(v)<=1e-12 for v in means[i:i+99]) for i in (2,101)]
    return dict(gain=means[0],vsF=means[1],worst=low,wins=wins,ties=ties,
                passed=means[0]>=.001 and means[1]>0 and low>0 and min(wins)>=95)

def factors(d):
    return [log2(q/p) if p else 0. for p,q in zip(d['p'],d['q'],strict=True)]

def moments(d,law,g):
    mu=fsum(p*x for p,x in zip(d[law],g))
    var=fsum(p*(x-mu)**2 for p,x in zip(d[law],g))
    assert (mu<=1e-12 if law=='p' else mu>=-1e-12)
    return mu,var

def sensitivity(w,data,positions):
    by=groupbykey(positions)
    sheets=Counter(p[3] for p in positions)
    H=len(sheets)
    assert H>=2
    cases={}
    for law in 'pq':
        for mode in ['single','shared']:
            cases[law,mode]=dict(seed=[random.Random(f'ends/sim/{w}/{law}/{mode}/{j}') for j in range(100)],
                mean=0.,var=0.,res=[[0.]*200 for _ in range(100)],
                block=[dict.fromkeys(sheets,0.) for _ in range(100)])
    conditional=[]
    for key,d in enumerate(data):
        where=[positions[i][3] for i in by[key]]
        weights=[1/(H*sheets[h]) for h in where]
        g=factors(d)
        diff,move=alternatives(d)
        muvar={law:moments(d,law,g) for law in 'pq'}
        conditional.append(muvar)
        for (law,mode),c in cases.items():
            cdf=list(accumulate(d[law]))
            assert abs(cdf[-1]-1)<1e-10
            mu,var=muvar[law]
            c['mean']+=sum(weights)*mu
            c['var']+=var*(sum(x*x for x in weights) if mode=='single' else sum(weights)**2)
            for rng,row,block in zip(c['seed'],c['res'],c['block']):
                for i,(h,t) in enumerate(zip(where,weights)):
                    if mode=='single' or i==0:e=bisect.bisect_right(cdf,rng.random())
                    assert d[law][e]>0
                    row[0]+=t*g[e]
                    row[1]+=t*log2(d['q'][e]/d['F'][e])
                    block[h]+=t*g[e]
                    if e in diff:
                        for j,x in enumerate(diff[e],2):row[j]+=t*x
    summary={}
    for (law,mode),c in cases.items():
        draws=[screen(row,(row[0]-max(block.values()))*H/(H-1)) for row,block in zip(c['res'],c['block'])]
        a=[d['gain'] for d in draws]
        summary[law+'_'+mode]=dict(mean=c['mean'],var=c['var'],sample=fmean(a),dispersion=pvariance(a),
            minimum=sum(x>=.001 for x in a),full=sum(d['passed'] for d in draws),draws=draws)
    return dict(summary=summary,conditional=conditional)

def hits(d,e):
    a=max(d)
    return (a-d[e]<=1e-12)/sum(a-x<=1e-12 for x in d)

def score(w,data,pos,y,common):
    by=groupbykey(pos)
    bysheet=defaultdict(list)
    sub=defaultdict(lambda:defaultdict(list))
    moves={k:[[0]*99 for _ in range(4)] for k in 'TA'}
    raw=Counter()
    for key,d in enumerate(data):
        diff,mo=alternatives(d)
        for k in moves:
            for j,(a,b) in enumerate(zip(*mo[k])):
                for row,v in zip(moves[k],[a,int(a>0),b,b*len(by[key])]):row[j]+=v
        for i in by[key]:
            e=y[i]
            loc,kind,slot,h,fold,split,rule,_=pos[i]
            assert 0<=e<625 and e not in d['S']
            z=log2(d['q'][e]/d['p'][e])
            u=log2(d['q'][e]/d['F'][e])
            bysheet[h].append([z,u]+diff.get(e,[0.]*198))
            keys=['all',split,'repeated_key' if len(by[key])>1 else 'single_key']
            if rule=='strict':keys.append('strict')
            if tuple(pos[i][:6]) in common:keys.append('common')
            if not d['D']:role='no_donor'
            elif not d['b']:role='no_overlap'
            elif d['b'].bit_count()==len(d['D']):role='all_overlap'
            elif d['tv']<=1e-12:role='equal_mixtures'
            else:role='changed'
            keys.extend([role,'offered' if e in diff else 'outside'])
            if e not in diff and role=='changed':keys.append('changed_outside')
            raw[role]+=1
            metrics=[z,u,max(0,z),min(0,z)]+[-log2(d[k][e]) for k in 'Fpq']+[hits(d[k],e) for k in 'Fpq']
            for k in keys:sub[k][h].append(metrics)
    cols='gain vsF positive negative lossF lossp lossq topF topp topq'.split()
    avg=lambda x:[fmean(v) for v in zip(*x,strict=True)]
    stats={k:dict(zip(cols,avg([avg(rows) for rows in x.values()])),sheets=len(x),n=sum(map(len,x.values()))) for k,x in sub.items()}
    block={h:avg(rows) for h,rows in sorted(bysheet.items())}
    mean=avg(block.values())
    gain={k:v[0] for k,v in block.items()}
    dr={h:fmean(t for g,t in gain.items() if h!=g) for h in gain}
    dg={q:fmean(t for g,t in gain.items() if g.split('-')[0]!=q) for q in sorted({h.split('-')[0] for h in gain})}
    rng=random.Random('ends/sheets/'+w)
    sims=sorted(fmean(rng.choices(list(gain.values()),k=len(gain))) for _ in range(2000))
    return dict(screen=screen(mean,min(dr.values())),summary=stats,sheets=gain,drop_sheet=dr,drop_gathering=dg,
                movement=moves,contrasts={'T':mean[2:101],'A':mean[101:]},bootstrap=[sims[49],sims[1949]])
