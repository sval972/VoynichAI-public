"""Separate grader, never loaded by the finder."""
import random,statistics
from collections import Counter
import numpy as np

def sixth(a):return sorted(a,reverse=True)[5] if len(a)>=6 else 0
def credit(a,b):return float(a>b)+.5*(a==b)
def truth_widths(raw,key,index):
    if key['lost']==index:return None
    y=key['tracks'][index]
    x=np.arange(768)
    at=y+np.rint((x-384)*key['slope']/1000).astype(int)
    g=np.frombuffer(raw,np.uint8).reshape(384,768)
    cols=(g[at[None,:]+np.arange(-4,5)[:,None],x]<140).any(axis=0)
    return [len(s) for s in ''.join('x' if v else '.' for v in cols).strip('.').split('x') if s]

def stage(raw,key,pred):
    # Independently check every delivered blank, including its start and width.
    g=np.frombuffer(raw,np.uint8).reshape(384,768)
    slope,tracks=pred
    x=np.arange(768)
    dy=np.round((x-384)*slope/1000).astype(int)
    prev=0
    for y,a,b,runs in tracks:
        assert prev<=a<b<=384 and y==(a+b-1)/2
        prev=b
        image_y=np.arange(a,b)[:,None]+dy
        valid=(image_y>=0)&(image_y<384)
        cols=((g[np.clip(image_y,0,383),x]<140)&valid).any(axis=0)
        marks=[i for i,v in enumerate(cols) if v]
        assert runs==[[i+1,j-i-1] for i,j in zip(marks,marks[1:]) if j-i>=2]
    key=key.copy()
    key['raster']=[truth_widths(raw,key,i) for i in range(len(key['tracks']))]
    return dict(key=key,pred=pred)

def grade(data):
    k=data['key']
    s,t=data['pred']
    hi,lo=k['hi'],k['lo']
    z=k['tracks']
    # Reciprocal unique centers with at most 3 px deviation over the full width.
    relations=[[] if i==k['lost'] else [j for j,(y,*_) in enumerate(t)
               if abs(y-u)+.384*abs(s-k['slope'])<=3] for i,u in enumerate(z)]
    reverse=Counter(j for v in relations for j in v)
    genuine=[len(v)==1 and reverse[v[0]]==1 for v in relations]
    ok=[g and v[0]==i for i,(g,v) in enumerate(zip(genuine,relations))]
    bands=[[j for j,(_,a,b,_) in enumerate(t) if a<=y+4 and b>y-4] for y in z]
    nmatch=Counter(j for v in bands for j in v)
    eligible=len(z)==len(t)
    correct=eligible and ok[hi] and ok[lo]
    ret=dict(rows=len(z),detected=len(t),same_count=eligible,found=sum(genuine),absent=relations.count([]),
             ambiguous=sum(not g and bool(v) for g,v in zip(genuine,relations)),
             wrong_index=sum(genuine)-sum(ok),splits=sum(len(v)>1 for v in bands),
             merges=sum(nmatch[j]>1 for j in range(len(t))),unmatched_tracks=len(t)-len(reverse),
             valid=correct,wrong_pair=eligible and not correct,uncalled=not eligible)
    for which in ('latent','oracle','raster'):
        a,b=[k[which][i] for i in (hi,lo)]
        ret[which]=None if a is None or b is None else [sixth(a),sixth(b)]
    offered=[sixth([r[1] for r in t[i][3]]) for i in (hi,lo)] if eligible else None
    ret['returned']=offered
    ret['auto']=offered if correct else None
    ret['false_confident']=eligible and not correct and offered[0]!=offered[1]
    ret['false_win']=eligible and not correct and offered[0]>offered[1]
    assert ret['found']+ret['absent']+ret['ambiguous']==len(z)
    return ret

def summary(rows,tag):
    out={k:sum(v[k] for v in rows) for k in rows[0] if k not in ('auto','latent','raster','oracle','returned')}
    n=len(rows)
    out['n']=n
    for k in ('auto','latent','raster','oracle','returned'):
        valid=[r[k] for r in rows if r[k]!=None]
        z=Counter(credit(*v) for v in valid)
        low=(z[1]+.5*z[.5])/n
        out[k]=dict(win=z[1],tie=z[.5],loss=z[0],missing=n-len(valid),zeros=sum(v.count(0) for v in valid),
                    low=low,high=low+(n-len(valid))/n)
    assert out['valid']+out['uncalled']+out['wrong_pair']==n
    t=[r for r in rows if r['valid']]
    for k in ('latent','oracle','raster'):
        out['movement_'+k]=sum(r[k]!=r['auto'] for r in t)
        out['decision_'+k]=sum(credit(*r[k])!=credit(*r['auto']) for r in t)
    rng=random.Random('whole/resample/'+tag)
    stats=[]
    for _ in range(2000):
        sample=rng.choices(rows,k=n)
        auto=sum(credit(*r['auto']) for r in sample if r['valid'])/n
        delta=auto-sum(credit(*r['latent']) for r in sample)/n
        stats.append((auto,delta))
    out['resample']=[[sorted(v)[i] for i in (49,1949)] for v in zip(*stats)]
    return out
