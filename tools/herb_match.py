"""Sheet-normalized exact arithmetic and conditional profile controls."""
import sys
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parent))
import herb_frame as frame
from herb_frame import KEYS,need,quire,OUT
CONTROLS=('shape','occupancy')

def dot(a,b):return sum((x*y for x,y in zip(a,b,strict=True)),F())
def moment(a,b):
    n=len(a)
    left=sum(a)/F(n)
    right=sum(b)/F(n)
    var=sum((x-left)**2 for x in a)*sum((x-right)**2 for x in b)/(n-1) if n>1 else F()
    return dict(mean=n*left*right,variance=var,low=dot(sorted(a),sorted(b,reverse=True)),high=dot(sorted(a),sorted(b)))
def permute(terms,occ):
    out={}
    for control in CONTROLS:
        bins=defaultdict(list)
        for word,n in sorted(occ.items()):
            bins[n if control=='occupancy' else 0].append(word)
        totals=Counter()
        for keys in bins.values():
            k=len(keys)
            a,b=zip(*(terms[t][:2] for t in keys))
            s=moment(a,b)
            totals.update(s)
            totals.update(types=k,blocks=1,movable=k if k>1 else 0,
                active=int(s['variance']>0),active_types=k if s['variance'] else 0,
                forced=s['mean'] if not s['variance'] else 0,
                singleton=s['mean'] if k==1 else 0)
            need(s['low']<=dot(a,b)<=s['high'])
        out[control]=totals
    return out

def sheet_mean(sheets):
    by=defaultdict(Counter)
    for v in sheets.values():
        n=sum(v.values())*len(sheets)
        for (z,t),q in v.items():
            need(q>0)
            by[z][t]+=F(q,n)
    need(sum(map(lambda x:sum(x.values()),by.values()))==1)
    return by
def calculate(data,details=True):
    if any(not data[k] for k in KEYS):return None
    freq=[sheet_mean(data[k]) for k in KEYS]
    common=set.intersection(*map(set,freq))
    occupancy=Counter(key for k in KEYS[2:] for v in data[k].values() for key in v)
    kept=F()
    mass=[F()]*4
    sums=[F()]*4
    table={}
    ctrl={k:Counter() for k in CONTROLS}
    for z in sorted(common):
        ms=[sum(x[z].values()) for x in freq]
        wt=min(ms)
        kept+=wt
        mass=[x+y for x,y in zip(mass,ms)]
        probs=[Counter({t:q/n for t,q in x[z].items()}) for x,n in zip(freq,ms)]
        terms={}
        names=sorted(set.union(*map(set,probs)))
        scores=[1000*wt*sum((probs[i][t]*probs[j][t] for t in names),F()) for i,j in product((0,1),(2,3))]
        sums=[x+y for x,y in zip(sums,scores)]
        for t in names:
            a=1000*wt*(probs[0][t]-probs[1][t])
            b=probs[2][t]-probs[3][t]
            terms[t]=(a,b,a*b)
        d=sum(t[2] for t in terms.values())
        need(d==scores[0]-scores[1]-scores[2]+scores[3])
        if details:
            controls=permute(terms,{t:occupancy[z,t] for t in names if occupancy[z,t]})
            for k in ctrl:ctrl[k].update(controls[k])
            table[z]=dict(weight=wt,masses=ms,scores=scores,D=d,terms=terms,controls=controls)
    x,y,u,v=sums
    total=x-y-u+v
    out=dict(scores=sums,margins=[x-y,x-u],D=total,weight=kept,n_shapes=len(common),
            outside=[1-x for x in mass],trim=[x-kept for x in mass])
    if details:
        need(sum(t['D'] for t in table.values())==total)
        out.update(table=table,controls=ctrl)
    return out

def omit(data,rem):
    return {c:{h:v for h,v in pool.items() if h not in rem} for c,pool in data.items()}
def supported(data):
    return all(len(v)>=2 and sum(sum(t.values()) for t in v.values())>=50 for v in data.values())
def panel(data):
    all_sheets=set(h for v in data.values() for h in v)
    need(len(all_sheets)==sum(map(len,data.values())))
    runs={}
    for key in ['full']+sorted(all_sheets)+sorted(set(map(quire,all_sheets))):
        x=omit(data,{h for h in all_sheets if h==key or quire(h)==key})
        out=calculate(x,key=='full')
        runs[key]=dict(cells={k:[len(y),sum(sum(t.values()) for t in y.values())] for k,y in x.items()},
                       supported=supported(x),out=out)
    return runs
def decisions(local,strict):
    x=local['full']['out']
    need(x and x['n_shapes']>=3 and local['full']['supported'])
    m=x['controls']['shape']
    delta=x['D']-m['mean']
    y=strict['full']['out']
    return dict(positive=x['D']>0,margins=min(x['margins'])>0,
           identity=m['variance']>0 and delta>0 and delta**2>=4*m['variance'],
           deletions=all(t['out'] and t['out']['D']>0 for k,t in local.items() if '-' in k),
           strict=bool(y and y['weight']>0 and strict['full']['supported'] and y['D']>0 and min(y['margins'])>0))
def convert(x):
    if isinstance(x,F):return str(x)
    if isinstance(x,dict):return {str(k):convert(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [convert(v) for v in x]
    return x
def coded(full):
    names=sorted({word for bag in full.values() for word in bag})
    code={w:i for i,w in enumerate(names)}
    saved={}
    for (w,arm,c,h),bag in sorted(full.items()):
        saved.setdefault(w,{}).setdefault(arm,{}).setdefault(c,{})[h]=[
           [frame.shape(t),code[t],n] for t,n in sorted(bag.items())]
    return names,saved
def interpret(s):
    return {c:{h:{(z,t):n for z,t,n in v} for h,v in s.get(c,{}).items()} for c in KEYS}
def once():
    frame.verify('freeze.json')
    (OUT/'run').mkdir()
    meta,full=frame.collect(True)
    need(frame.body(meta)==(OUT/'opportunity.json').read_bytes())
    names,saved=coded(full)
    frame.save('run/counts.json',saved)
    r={}
    passing=True
    for w,s in saved.items():
        res={a:panel(interpret(s[a])) for a in frame.ARMS}
        check=decisions(res['local'],res['strict'])
        passing=passing and all(check.values())
        r[w]=dict(arms=res,checks=check)
    need(set(r)==set(frame.VIEWS))
    frame.save('run/contrasts.json',convert(r))
    if passing:
        choices=[]
        for w in frame.VIEWS:
            choices.append({t:g for row in r[w]['arms']['local']['full']['out']['table'].values()
                 for t,(x,y,g) in row['terms'].items() if x>0 and y>0})
        top=sorted(set(choices[0])&set(choices[1]),key=lambda t:(-min(x[t] for x in choices),names[t]))[:5]
        frame.save('run/nominees.json',{t:names[t] for t in top})
if __name__=='__main__':
    need(sys.argv[1:]==['once'] and __debug__ and sys.flags.no_site and sys.flags.isolated and sys.dont_write_bytecode)
    once()
