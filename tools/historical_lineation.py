"""Exposed Folger and AM 302, paired layouts and opposing endings. Local only."""
from collections import defaultdict,Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import chain
from math import comb,fsum
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import paired_historical_reflow as old
from tools.menota_headwords import DECLARATIONS,TABLE_SHA
from tools.menota_paired_sources import PINS

OUT=ROOT/'reports/historical_lineation'
ARMS=('original','fixed','alternating_width')
# Paired units, words, runs, limits, windows, six margins (hundredths of pp).
EXPECTED={
    'poems':(152,14684,152,[41,31,51],[1368,1538,1570],[4064,4097,225,204,148,211]),
    'facs':(139,13279,204,[51,39,63],[584,724,750],[-34,-76,-9,-7,18,21]),
    'dipl':(140,13277,204,[53,40,66],[584,751,770],[-34,-85,-26,-12,53,126])}


def inputs(panel):
    assert Path.cwd().resolve()==ROOT and panel in EXPECTED
    if panel=='poems':
        blocks,z=old.poems()
        assert (set(map(int,blocks))==set(range(1,155))-{99,126}
                and z['numbered_verse_lines']==2155 and z['retained_lines']==1824)
    else:
        assert sha256(DECLARATIONS.read_bytes()).hexdigest()==TABLE_SHA
        assert PINS['AM-302-fol']=='db6482895891b85e086451c52dea48dd1f1dad208ecfa37a4229e039fa50d718'
        blocks,z=old.law(old.body('AM-302-fol'),panel)
        assert [z.get(k,0) for k in ('lb','lb_inside_word','pb','cb','paragraphs','complete_lines')]==[5011,1085,174,0,2,2374]
    return blocks


def layouts(original,limits):
    fixed=old.wrap(original,limits[:1])
    alternating=old.wrap(original,limits[1:])
    tokens=list(chain.from_iterable(original))
    indexes=[]
    for lines in (original,fixed,alternating):
        at=0
        part=[]
        for line in lines:
            row=list(range(at,at+len(line)))
            assert row and all(tokens[i] is x for i,x in zip(row,line,strict=True))
            part.append(row)
            at+=len(line)
        assert at==len(tokens)
        indexes.append(part)
    return tokens,indexes


def restore(panel):
    blocks=inputs(panel)
    lengths=sorted(sum(1+len(t) for t in row)-1 for parts in blocks.values()
                   for run in parts for row in run)
    midpoint=(lengths[(len(lengths)-1)//2]+lengths[len(lengths)//2]+1)//2
    prior=old.compare(blocks)
    n,w,r,limits,windows,margins=EXPECTED[panel]
    assert [midpoint, midpoint-max(1,midpoint//4), midpoint+max(1,midpoint//4)]==limits
    assert (prior['paired_documents'],prior['paired_words'],prior['runs'],prior['widths'])==(n,w,r,limits)
    assert [prior['arms'][k]['windows'] for k in ARMS]==windows
    actual=[v for k in ARMS for v in prior['arms'][k]['margins']]
    assert all(abs(a*10000-b)<=.50000001 for a,b in zip(actual,margins,strict=True))
    units=[]
    for parts in blocks.values():
        retained=[]
        for run in parts:
            seq,arms=layouts(run,limits)
            if min(map(len,arms))>=4:
                retained.append((seq,arms))
        if retained:
            units.append(retained)
    assert len(units)==n and sum(map(len,units))==r and sum(len(seq) for u in units for seq,_ in u)==w
    meta=dict(units=n,runs=r,words=w,widths=limits,windows=windows,margins=actual,
              lost_runs=prior['excluded_runs'],before_units=len(blocks))
    return units,meta


def mean(xs):
    return fsum(xs)/len(xs)


def omissions(xs):
    if len(xs)<2:
        return None
    total=fsum(xs)
    avg=total/len(xs)
    lo,hi=[(total-z)/(len(xs)-1) for z in (max(xs),min(xs))]
    return [lo,hi,max(abs(lo-avg),abs(hi-avg))]


def probabilities(units,k=3000):
    hist=[Counter(x for seq,_ in u for x in seq) for u in units]
    total=sum(hist,Counter())
    mass=total.total()
    out=[]
    for own in hist:
        n=mass-own.total()
        assert n>=k
        denominator=comb(n,k)
        scores={f:comb(n-f,k)/denominator for f in {total[x]-own[x] for x in own}}
        assert len(set(scores.values()))==len({min(n-k+1,f) for f in scores})
        out.append({x:scores[total[x]-own[x]] for x in own})
    return out,[mass-max(x.total() for x in hist),mass-min(x.total() for x in hist)]


def line_rows(unit,lookup,j,trim):
    c=Counter()
    z=[]
    for seq,layouts_ in unit:
        for line in layouts_[j][:len(layouts_[j])-trim]:
            c['lines']+=1
            if len(line)<3:
                c['short']+=1
                continue
            y=seq[line[-1]]
            body=[lookup[seq[i]] for i in line[1:-1] if len(seq[i])==len(y)]
            if not body:
                c['unmatched']+=1
                continue
            f=lookup[y]
            z.append((f,mean(body)))
            c['scored']+=1
            c['candidates']+=len(body)
            c['unequal']+=any(x!=f for x in body)
    assert c['lines']==c['short']+c['unmatched']+c['scored']
    return c,(tuple(map(mean,zip(*z))) if z else None)


def layout_summary(allrows):
    support=[{i for i,(c,x) in enumerate(arm) if x} for arm in allrows]
    common=set.intersection(*support)
    out={}
    for method in ('individual','common'):
        gaps=[]
        data={}
        for k,arm,active in zip(ARMS,allrows,support):
            use=active if method=='individual' else common
            scope=set(range(len(arm))) if method=='individual' else use
            z={key:sum(arm[i][0][key] for i in scope) for key in
               ('lines','short','unmatched','scored','candidates','unequal')}
            selected=[arm[i][1] for i in sorted(use)]
            delta=[x-y for x,y in selected]
            gaps.append(delta)
            z.update(units=len(use),rates=list(map(mean,zip(*selected))) if selected else None,
                     gap=mean(delta) if selected else None,omit=omissions(delta))
            data[k]=z
        out[method]=data
    out['supported']=len(common)>=30 and min(z['scored'] for z in out['common'].values())>=150
    out['contrasts']={}
    for k,v in zip(ARMS[1:],gaps[1:]):
        delta=[a-b for a,b in zip(gaps[0],v,strict=True)]
        out['contrasts'][k]=dict(diff=mean(delta) if delta else None,omit=omissions(delta))
    return out


def opposition(seq,orig,reflow):
    first={row[0] for row in orig+reflow}
    last=[{row[-1] for row in arm}-{len(seq)-1}-first for arm in (orig,reflow)]
    sides=[last[0]-last[1],last[1]-last[0]]
    groups=defaultdict(lambda:[[],[]])
    for side,ids in enumerate(sides):
        for t in ids:
            groups[len(seq[t])][side].append(t)
    return groups


def endpoints(unit,lookup,j):
    c=Counter()
    values=[]
    for seq,arms in unit:
        for x,y in opposition(seq,arms[0],arms[j]).values():
            n,m=len(x),len(y)
            c['left']+=n
            c['right']+=m
            if not n*m:
                continue
            c['strata']+=1
            c['disjoint']+=min(n,m)
            c['left_used']+=n
            c['right_used']+=m
            c['reused']+=n*(m>1)+m*(n>1)
            a,b=([lookup[seq[t]] for t in side] for side in (x,y))
            more=sum(i>v for i in a for v in b)
            tie=sum(i==v for i in a for v in b)
            c.update(dict(pairs=n*m,ties=tie,wins=more))
            values.append((F(2*more+tie,2*n*m),mean(a)-mean(b)))
    return c,(sum(x for x,y in values)/len(values),mean([y for x,y in values])) if values else None


def summarize_end(rows):
    c={k:sum(v[k] for v,q in rows) for k in
       ('left','right','left_used','right_used','strata','pairs','wins','ties','disjoint','reused')}
    c['extra']=2*c['pairs']-c['left_used']-c['right_used']
    rr=[q for v,q in rows if q is not None]
    c.update(units=len(rr),supported=len(rr)>=30 and c['disjoint']>=100)
    if len(rr)>=2:
        r,d=zip(*rr)
        total=sum(r)
        lo=(total-max(r))/(len(r)-1)
        hi=(total-min(r))/(len(r)-1)
        c.update(rate=float(total/len(r)),omit_rate=omissions(r),diff=mean(d),omit_diff=omissions(d),
                 min_disjoint=c['disjoint']-max(v['disjoint'] for v,q in rows),
                 positive=lo>F(1,2),reverse=hi<F(1,2))
    elif rr:
        c.update(rate=float(rr[0][0]),diff=rr[0][1])
    return c


def analyze(units,k=3000):
    scores,training=probabilities(units,k)
    result=dict(fit_range=training)
    for key,trim in [('complete',0),('trimmed',1)]:
        result[key]=layout_summary([[line_rows(u,s,j,trim) for u,s in zip(units,scores)] for j in range(3)])
    result['choices']={name:summarize_end([endpoints(u,s,j) for u,s in zip(units,scores)])
                       for j,name in enumerate(ARMS) if j}
    return result


def save(name,report):
    raw=(json.dumps(report,sort_keys=True,indent=1)+'\n').encode()
    OUT.mkdir(exist_ok=True)
    path=OUT/(name+'.json')
    if path.exists():
        assert path.read_bytes()==raw
    else:
        with path.open('xb') as f:
            f.write(raw)
    print(name,len(raw),sha256(raw).hexdigest(),flush=True)
