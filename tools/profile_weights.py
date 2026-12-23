"""Shares, contributions and anonymous ranges from E2448 unit counts."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
from math import comb
import sys,json

sys.path.insert(0,str(Path(__file__).resolve().parent))
import profile_alternatives as alt
pp=alt.pp
HAND='1235'
MODES=('panel','sheet','gathering')


def ratio(n,d):
    return None if d==0 else F(n,d)


def buckets(bank,scope,mode):
    c=defaultdict(Counter)
    for k,v in bank[scope].items():
        c[pp.group(k) if mode=='gathering' else k].update(v)
    return c


def shares(bank,scope,mode):
    c=buckets(bank,scope,mode)
    n=sum(x.total() for x in c.values()) if mode=='panel' else len(c)
    weights=defaultdict(F)
    for k,values in c.items():
        for p,x in values.items():
            weights[p[0]]+=F(x,n if mode=='panel' else n*values.total())
    if n:
        pp.pc.require(sum(weights.values())==1,'share sum')
    return {h:weights[h] if n else None for h in HAND}


def contribution(bank,mode):
    full=buckets(bank,'all',mode)
    n=sum(c.total() for c in full.values()) if mode=='panel' else len(full)
    if not n:
        return {s:dict.fromkeys(HAND) for s in ('train','validation')}
    by_split={}
    for split in ('train','validation'):
        out=Counter()
        for k,c in buckets(bank,split,mode).items():
            for p,v in c.items():
                out[p[0]]+=F(v,n if mode=='panel' else n*full[k].total())
        by_split[split]={h:out[h] for h in HAND}
    pp.pc.require(all(sum(out[h] for out in by_split.values())==x
                      for h,x in shares(bank,'all',mode).items()),'split sum')
    return by_split


def occupancy(bank,level):
    c=buckets(bank,'all',level)
    n=sum(x.total() for x in c.values())
    # Within an anonymous size band, report per-unit weights and band contributions.
    rows={}
    for size in sorted(set(x.total() for x in c.values())):
        selected=[x for x in c.values() if x.total()==size]
        rows[size]=dict(units=len(selected),per_unit_panel=F(size,n),per_unit_equal=F(1,len(c)),
                        per_unit_pairs=ratio(comb(size,2),sum(comb(x.total(),2) for x in c.values())),
                        change_per_unit=F(1,len(c))-F(size,n))
    return rows


def headline(bank,scope):
    rates={f'{m}_{h}':v for m in MODES for h,v in shares(bank,scope,m).items()}
    for between in (False,True):
        x=pp.pairs(bank,scope,between)
        tag='between' if between else 'within'
        rates[tag+'_coverage']=ratio(x['usable'],x['units'])
        for f in pp.FIELDS:
            y=x[f]
            rates[tag+'_'+f+'_pooled']=ratio(y['pairs'],x['pairs'])
            rates[tag+'_'+f+'_units']=ratio(y['mixed_units'],x['usable'])
            rates[tag+'_'+f+'_equal']=F(y['equal_unit']) if y['equal_unit'] is not None else None
    for rule in ('H','H_given_I','H_given_L','H_given_LI'):
        d=alt.opportunities(bank,scope,rule)
        rates[rule+'_nearby']=ratio(d['both_pairs'],d['total_pairs'])
    return rates


def omit(bank,level,key):
    return {s:{k:v for k,v in b.items() if (k if level=='sheet' else pp.group(k))!=key}
            for s,b in bank.items()}


def sweep(bank,level):
    allkeys=set(buckets(bank,'all',level))
    out={}
    for scope in pp.pc.SCOPES:
        base=headline(bank,scope)
        keys=set(buckets(bank,scope,level))
        limits={k:Counter() for k in base}
        for key in allkeys:
            r=headline(omit(bank,level,key),scope)
            if key not in keys:
                pp.pc.require(r==base,'unrepresented loss changed scope')
            for k,v in r.items():
                limits[k][v]+=1
        out[scope]={k:dict(base=base[k],minimum=min((v for v in c if v is not None),default=None),
                        maximum=max((v for v in c if v is not None),default=None),undefined=c[None],
                        changes=sum(n for v,n in c.items() if v!=base[k])) for k,c in limits.items()}
    return out


def tables(bank):
    return dict(split={m:contribution(bank,m) for m in MODES},
                sizes={l:occupancy(bank,l) for l in pp.pc.LEVELS},
                omissions={l:sweep(bank,l) for l in pp.pc.LEVELS})


if __name__=='__main__':
    print(json.dumps(tables(pp.read()),default=str,indent=2,sort_keys=True))
