"""No interrupted word input. Score only independent uninterrupted P0 records."""
from collections import Counter,defaultdict
from statistics import fmean
from math import log2,fsum
from random import Random
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run_position_scope as q
from run_position_scope import need

DIM=25*25*8
MODES=('CC','RR','RC','CR')
def pos(n,i):
    assert 0<i<n-1
    return min(3,i),min(3,n-1-i)

def laws(rows,bank,h):
    obs=defaultdict(Counter)
    for r in rows:
        assert not r.cut
        if r.sheet==h:continue
        for i in r.use:
            x=bank[r.key][i]
            for k in (None,r.n,pos(r.n,i)):
                obs[k][x]+=1
    totals={k:v.total() for k,v in obs.items()}
    need(totals[None]>0)
    def log(k,x):
        g=(obs[None][x]+1)/(totals[None]+DIM)
        return log2(g if k is None else (obs[k][x]+32*g)/(totals.get(k,0)+32))
    return log

def side(t,j):
    start,n=(t.cut,t.n-t.cut) if j else (0,t.cut)
    return [(i,pos(n,i-start),pos(t.n,i)) for i in t.use if start<=i<start+n]

def geometry(rows):
    out={}
    for label,ts in [('admitted',[t for t in rows if t.cut]),('supported',[a[0] for a in q.support(rows)])]:
        by=Counter(t.sheet for t in ts)
        blocks=[]
        for j in range(2):
            xy=[[s!=l for _,s,l in side(t,j)] for t in ts]
            blocks.append(dict(slots=sum(map(len,xy)),moving=sum(map(sum,xy)),
                rows=sum(map(any,xy)),sheets=len({t.sheet for t,z in zip(ts,xy) if any(z)}),
                mean_fraction=fmean(map(fmean,xy)) if xy else None))
        out[label]=dict(by_sheet=by,effective=len(ts)**2/sum(m*m for m in by.values()) if ts else None,
             both=sum(all(any(s!=l for _,s,l in side(t,j)) for j in (0,1)) for t in ts),halves=blocks)
    return out

def diagnostic(rows,bank,fitted):
    groups=defaultdict(list)
    for r in rows:
        law=fitted[r.sheet]
        tmp=defaultdict(list)
        for i in r.use:
            c=pos(r.n,i)
            feat=bank[r.key][i]
            lp=law(c,feat)
            z=(lp-law(None,feat),lp-law(r.n,feat),lp-fmean(law(c,x) for x in bank[r.key].values()))
            label='both' if r.n==3 else 'second' if i==1 else 'penultimate' if i==r.n-2 else 'deeper'
            for key in ['all',label,'length'+str(r.n)]:
                tmp[key].append(z)
        for k,z in tmp.items():
            groups[k].append((r.sheet,len(z),list(map(fmean,zip(*z)))))
    def report(g):
        by=defaultdict(list)
        for h,n,z in g:by[h].append(z)
        scores={h:list(map(fmean,zip(*ls))) for h,ls in by.items()}
        return dict(sheets=len(by),rows=len(g),slots=sum(n for h,n,z in g),
                    bits=list(map(fmean,zip(*scores.values()))),per_sheet=scores)
    return {k:report(g) for k,g in groups.items()}

def sign(x):
    return (x>1e-12)-(x< -1e-12)
def decision(scores):
    per={h:list(map(fmean,zip(*g))) for h,g in scores.items()}
    if not per:return dict(call='?',means=None,drops={},sides='??')
    avg=list(map(fmean,zip(*per.values())))
    drops={s:fmean(fmean(z) for h,z in per.items() if h!=s) if len(per)>1 else None for s in per}
    vals=avg+list(drops.values())
    call='?'
    if None not in vals:
        if all(sign(x)==1 for x in vals):call='R'
        if all(sign(x)==-1 for x in vals):call='C'
    return dict(call=call,means=avg+[fmean(avg)],drops=drops,sides=''.join({-1:'C',1:'R',0:'?'}[sign(v)] for v in avg))

def draw(w,i,mode,t,full,left,right,pairs):
    seed=f'RunRole20261221/{w}/{i}/{t.page}/{t.num}/{mode}'
    rng=Random(seed)
    if mode=='CC':
        r=rng.choice(full)
        return r,r
    if mode=='RR':return rng.choice(pairs)
    return (rng.choice(left),rng.choice(full)) if mode=='RC' else (rng.choice(full),rng.choice(right))

def controls(w,rows,bank,fits):
    pool=list(q.support(sorted(rows,key=lambda r:r.key)))
    out={}
    for mode in MODES:
        panels=[]
        reuse=Counter()
        for i in range(200):
            rowscores=defaultdict(list)
            seen=Counter()
            for t,*options in pool:
                x,y=draw(w,i,mode,t,*options)
                assert (mode=='CC')==(x.key==y.key)
                seen.update({x.key,y.key})
                law=fits[t.sheet]
                s=[]
                for j,r in enumerate((x,y)):
                    assert r.sheet==t.sheet and not r.cut
                    offset=t.cut if mode[j]=='R' and j else 0
                    z=[]
                    for k,run,line in side(t,j):
                        value=bank[r.key][k-offset]
                        z.append(law(run,value)-law(line,value))
                    s.append(fmean(z))
                rowscores[t.sheet].append(s)
            reuse.update(seen)
            panels.append(decision(rowscores)|dict(distinct=len(seen),uses=sum(seen.values()),peak=max(seen.values(),default=0)))
        calls=Counter(p['call'] for p in panels)
        ok=(calls[mode[0]]>=160 and 200-calls['?']-calls[mode[0]]<=10) if mode in ('CC','RR') else 200-calls['?']<=10
        out[mode]=dict(calls=calls,sides=Counter(p['sides'] for p in panels),passed=ok,panels=panels,
            use_histogram=Counter(reuse.values()),distinct=len(reuse),max_uses=max(reuse.values(),default=0))
    return out

def main():
    import check_run_position_controls as audit
    data=q.fetch('layout')
    old=q.fetch('opportunities')
    assert q.inventory(data)==old
    got,source=q.intake(True)
    assert got['exposure']==[z for z in data['exposure'] if z[-2]=='ordinary']
    out={}
    for w in q.src.VERSIONS:
        rows=q.load(data,w)
        ordinary=q.load(got,w)
        need(ordinary==[t for t in rows if not t.cut])
        tokens={key:v for (s,key),v in source.items() if s==w}
        need(len(tokens)==len(ordinary) and all(set(tokens[t.key])==set(t.use) for t in ordinary))
        fit={h:laws(ordinary,tokens,h) for h in {r.sheet for r in ordinary}}
        out[w]=dict(geometry=geometry(rows),positions=diagnostic(ordinary,tokens,fit),cases=controls(w,rows,tokens,fit))
        audit.audit(w,rows,tokens,out[w],old[w])
    q.save('ordinary',out)
    for w,v in out.items():
        print(w,v['positions']['all']['bits'])
        for k,z in v['cases'].items():print(k,z['calls'],z['sides'])

if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and sys.flags.no_site and sys.argv[1:]==['ordinary']):
        raise SystemExit(2)
    if (q.OUT/'ordinary.json').exists():raise SystemExit(2)
    with (q.OUT/'ordinary.start').open('xb') as f:f.write(b'ordinary only\n')
    main()
