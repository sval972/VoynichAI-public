"""Prospective E1170 geometry-only comparisons; no file or image access."""
from functools import lru_cache
from itertools import combinations
from fractions import Fraction
from math import lcm
import re
import numpy as np

PAGES=('f36r','f38r','f39r')

def width(row):
    if row['status']!='ASSESSABLE':return None
    for key in ('left','right'):
        v=row[key]
        assert len(v)==2 and all(type(x) is int for x in v) and v[1]-v[0]>=28
        assert row[key+'_kind'] in ('FIXED_PAGE_REFERENCE','ILLUSTRATION_CONTOUR')
        assert row[key+'_reason'] and 'text_end' not in row[key+'_kind'].lower()
    lo=row['right'][0]-row['left'][1];hi=row['right'][1]-row['left'][0]
    assert 0<lo<=hi
    return [lo,hi]

def lock_valid(g):
    assert g['counts_not_opened'] is True and set(g['pages'])==set(PAGES)
    for page,p in g['pages'].items():
        assert type(p['ordinal_alignment_secure']) is bool
        assert p['rows'] and [r['ordinal'] for r in p['rows']]==list(range(1,len(p['rows'])+1))
        for r in p['rows']:
            assert r['status'] in ('ASSESSABLE','UNASSESSABLE') and r['reason']
            width(r)
    return True

def certain_pairs(rows):
    out=[]
    for i,j in combinations(range(len(rows)),2):
        a,b=rows[i]['width'],rows[j]['width']
        if a[1]<b[0]:out.append((i,j))
        elif b[1]<a[0]:out.append((j,i))
    return out

def matching3(n,pairs):
    neighbors=[0]*n
    for i,j in pairs:neighbors[i]|=1<<j;neighbors[j]|=1<<i
    @lru_cache(None)
    def possible(mask,need):
        if need==0:return True
        active=[i for i in range(n) if mask>>i&1 and neighbors[i]&mask]
        if len(active)<2*need:return False
        i=active[0];rest=mask&~(1<<i)
        for j in active[1:]:
            if neighbors[i]>>j&1 and possible(rest&~(1<<j),need-1):return True
        return possible(rest,need)
    for k in (3,2,1):
        if possible((1<<n)-1,k):return k
    return 0

def oracle_matching3(n,pairs):
    for k in (3,2,1):
        for pp in combinations(pairs,k):
            if len({i for p in pp for i in p})==2*k:return k
    return 0

def project(packet,geometry,split):
    assert lock_valid(geometry)
    out=[];other=0;seen=set()
    for r in packet['rows']:
        assert r['analysis_role']=='train' and split[r['group']]['split']=='train'
        if r['page'] not in PAGES:other+=1;continue
        assert r['page'] in split[r['group']]['pages'] and r['group']==r['page'][:-1]
        assert r['locus'] not in seen;seen.add(r['locus'])
        assert type(r['K']) is int and 3<=r['K']<=64
        assert type(r['source_index']) is int and 0<=r['fold']<=4
        out.append({k:r[k] for k in ('source_index','locus','page','group','fold','K','analysis_role')})
    return dict(rows=out,nonselected_rows=other,total_rows=len(packet['rows']))

def align(frames,g):
    byview={v:[] for v in frames};logs=[]
    for page in PAGES:
        p=g['pages'][page];N=len(p['rows']);ok=p['ordinal_alignment_secure'];projected={}
        reasons=[]
        for v,f in frames.items():
            rr=sorted((r for r in f['rows'] if r['page']==page),key=lambda r:r['source_index'])
            for r in rr:
                m=re.fullmatch(re.escape(page)+r'\.([1-9][0-9]*)',r['locus'])
                if not m:ok=False;reasons.append(v+':nonliteral_ordinal');break
            ns=[int(r['locus'].rsplit('.',1)[1]) for r in rr] if all(re.fullmatch(re.escape(page)+r'\.([1-9][0-9]*)',r['locus']) for r in rr) else []
            if not ns or min(ns)!=1 or max(ns)>N or len(set(ns))!=len(ns):ok=False;reasons.append(v+':ordinal_range')
            projected[v]=dict(zip(ns,rr))
        if not any(N in rr for rr in projected.values()):ok=False;reasons.append('no_source_reaches_last_row')
        logs.append(dict(page=page,aligned=ok,physical_rows=N,reasons=reasons,source_ordinals={v:sorted(rr) for v,rr in projected.items()}))
        if not ok:continue
        for v,rr in projected.items():
            rows=[];excluded=[]
            for r in p['rows']:
                n=r['ordinal'];w=width(r)
                if w is None or n not in rr:excluded.append(dict(ordinal=n,reason='GEOMETRY_UNASSESSABLE' if w is None else 'SOURCE_ROW_ABSENT'));continue
                rows.append(dict(rr[n],ordinal=n,width=w))
            pairs=certain_pairs(rows)
            byview[v].append(dict(page=page,rows=rows,pairs=pairs,excluded=excluded,matching3=matching3(len(rows),pairs)))
    return byview,logs

def support(pages):
    return dict(rows=sum(len(p['rows']) for p in pages),aligned_pages=len(pages),pages_with_three_disjoint_pairs=sum(p['matching3']>=3 for p in pages),ready=sum(len(p['rows']) for p in pages)>=20 and len(pages)>=2 and sum(p['matching3']>=3 for p in pages)>=2)

def score(pages,values=None,oracle=False):
    if not pages:return Fraction(0)
    if oracle:
        total=Fraction(0)
        for j,p in enumerate(pages):
            ks=values[j] if values is not None else [r['K'] for r in p['rows']]
            dif=[ks[b]-ks[a] for a,b in p['pairs']]
            total+=Fraction(sum(dif),len(dif)) if dif else 0
        return total/len(pages)
    L=lcm(*(len(p['pairs']) or 1 for p in pages));s=0
    for j,p in enumerate(pages):
        ks=values[j] if values is not None else [r['K'] for r in p['rows']]
        coeff=[0]*len(ks)
        for a,b in p['pairs']:coeff[a]-=1;coeff[b]+=1
        s+=sum(c*k for c,k in zip(coeff,ks))*(L//(len(p['pairs']) or 1))
    return Fraction(s,L*len(pages))

def reference(pages,seed,oracle=False):
    rng=np.random.Generator(np.random.PCG64(seed));observed=score(pages,oracle=oracle);draws=[];ge=0
    for _ in range(1999):
        donors=[list(map(int,rng.permutation(len(p['rows'])))) for p in pages]
        ks=[[p['rows'][i]['K'] for i in ii] for p,ii in zip(pages,donors)]
        s=score(pages,ks,oracle);ge+=s>=observed;draws.append(dict(donors=donors,T=str(s)))
    rank=Fraction(1+ge,2000)
    return dict(T=str(observed),T_float=float(observed),rank=str(rank),rank_float=float(rank),passes=observed>=1 and rank<=Fraction(1,20),draws=draws)
