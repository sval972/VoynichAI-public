"""Frozen complete-prediction and joint B/C/D evaluation; no metric selection."""
import math
from collections import Counter
from fractions import Fraction as F
import numpy as np
from src.statistics.cross_line_collision import cohort as collision
from tools.E1126_collision_oracle import independent_cohort
from src.statistics.free_positional_adequacy import position
from src.statistics.cross_line_collision import envelope
CONTRASTS=('LINE_over_STATIC','LINE_over_WORD','WORD_over_STATIC')
MODELS=('LINE','WORD')

class BoundarySupport(Exception):
    pass

def near(a,b,tol=1e-8):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k,v in a.items():near(v,b[k],tol)
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):near(x,y,tol)
    elif isinstance(a,float):assert math.isfinite(a) and math.isfinite(b) and abs(a-b)<=tol,(a,b)
    else:assert a==b,(a,b)

def frame(rows,split,fit_groups,view):
    assert len(rows)=={'ZL_EVA':682,'IT_EVA':1575}[view]
    assert len({r['group'] for r in rows})=={'ZL_EVA':43,'IT_EVA':45}[view]
    assert len({r['source_index'] for r in rows})==len({r['locus'] for r in rows})==len(rows)
    for r in rows:
        assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages'] and r['group'] not in fit_groups[view][str(r['fold'])]
        ws=r['line'].split(' ');assert all(ws) and 3<=len(ws)==r['K']<=64 and sum(map(len,ws))==r['glyphs'] and len(r['line'])<=4096
    return sorted(rows,key=lambda r:r['source_index'])

def stats(groups,audit=False):
    c=(independent_cohort if audit else collision)(groups);ds=[];exact=[];cells=[0,0,0,0];bgroups=[]
    for g,lines in sorted(groups.items()):
        local=[0,0,0,0];values=[]
        for line in lines:
            ws=line.split(' ');assert len(ws)>=3 and all(ws)
            if audit:
                ls=list(map(len,ws));values.append(F((len(ws)-1)*ls[0]+ls[-1]-sum(ls),len(ws)-2))
                pairs=Counter((int(a[-1]=='y'),int(b[0]=='q')) for a,b in zip(ws,ws[1:]))
                for (y,q),n in pairs.items():local[2*y+q]+=n
            else:
                values.append(position(line)['D'])
                for i in range(1,len(ws)):local[2*int(ws[i-1].endswith('y'))+int(ws[i].startswith('q'))]+=1
        if audit:mean=sum(values,F(0))/len(values);exact.append(mean);value=float(mean)
        else:value=math.fsum(values)/len(values)
        ds.append(dict(group=g,lines=len(lines),D=value));bgroups.append(dict(group=g,cells=local))
        cells=[a+b for a,b in zip(cells,local)]
    if not sum(cells[:2]) or not sum(cells[2:]):raise BoundarySupport('Missing pooled previous-y category; no cohort drop')
    B=cells[3]/sum(cells[2:])-cells[1]/sum(cells[:2]);D=float(sum(exact,F(0))/len(exact)) if audit else math.fsum(r['D'] for r in ds)/len(ds)
    return dict(C=c,D=dict(groups=ds,D=D),B=dict(groups=bgroups,cells=cells,B=B))

def compare(observed,cohorts):
    assert len(cohorts)==39;result={}
    for key,margin in [('C',.001),('D',.10),('B',.05)]:
        e=envelope(observed[key][key],[s[key][key] for s in cohorts]);flag='NOT_FLAGGED_BY_THIS_CHECK'
        if e['observed']>e['high'] and e['observed']-e['median']>margin:flag='UNDER'
        elif e['observed']<e['low'] and e['median']-e['observed']>margin:flag='OVER'
        result[key]=dict(flag=flag,**e)
    return result

def bootstrap(groups,seed,audit=False):
    ix=np.random.Generator(np.random.PCG64(seed)).integers(0,len(groups),size=(2000,len(groups)));summary={};draws={}
    for key in CONTRASTS:
        values=[r['gains_bits'][key]/r['glyphs'] for r in groups]
        if audit:
            from tools.audit_E1141 import quantile
            xs=[math.fsum(values[i] for i in row)/len(groups) for row in ix];lo,hi=quantile(xs,.025),quantile(xs,.975)
        else:xs=np.array(values)[ix].mean(axis=1).tolist();lo,hi=map(float,np.quantile(xs,[.025,.975]))
        summary[key]=dict(mean=math.fsum(values)/len(groups),low=lo,high=hi,negative_groups=sum(v<0 for v in values),pooled=math.fsum(r['gains_bits'][key] for r in groups)/sum(r['glyphs'] for r in groups));draws[key]=xs
    return dict(indices=ix.tolist(),draws=draws,summary=summary)

def decision(configs):
    assert [c['configuration'] for c in configs]==['ZL_EVA','IT_EVA']
    good=all(c['prediction'][key]['mean']>margin and c['prediction'][key]['low']>0 for c in configs for key,margin in [('LINE_over_STATIC',.01),('LINE_over_WORD',.005)])
    good=good and all(c['generation']['LINE'][feature]['flag']=='NOT_FLAGGED_BY_THIS_CHECK' for c in configs for feature in ('C','D','B'))
    return 'BUDGETED_LOCAL_REINFORCEMENT_JOINT_CRITERION_MET' if good else 'LOCAL_REINFORCEMENT_JOINT_CRITERION_NOT_MET'
