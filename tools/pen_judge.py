"""Only the judge joins answer positions. No model or generator import."""
import numpy as np
from collections import Counter,defaultdict
from statistics import median
import itertools
def widths(spans,heights,blanks):
    d=[l-r for (_,r),(l,_) in zip(spans,spans[1:])]
    m=median(d[:3]+d[4:]);y=median(heights)
    return dict(center=d[3],blank=blanks[3],ref=m,ratio=d[3]/m if m>0 else None,
                stroke=d[3]/y if y>0 else None)
def real(page,row,k):
    U=[];heights=[];g=[]
    for a in row['parts'][k:k+8]:
        y,x=np.divmod(a['owner'],page.shape[1])
        if not len(y):return [],None
        U.append((int(x.min()),int(x.max())+1))
        heights.append(int(y.max()-y.min())+1)
    # Direct diagnostic on true band, includes overlaid dirt and unrelated marks.
    X,Y=zip(*row['track']);mid=np.interp(np.arange(page.shape[1]),X,Y).round().astype(int)
    for (_,r),(l,_) in zip(U,U[1:]):
        seq=largest=0
        for j in range(r,l):
            seq=seq+1 if not page[max(0,mid[j]-9):mid[j]+10,j].any() else 0
            largest=max(seq,largest)
        g.append(largest)
    return U,widths(U,heights,g)
def grid(tracks,rows):
    # At least half the observed baseline landmarks within 6 pixels.
    z=np.array([[sum(abs(t[x]-y)<=6 for x,y in r['track'])/len(r['track']) for r in rows] for t in tracks]).reshape(len(tracks),len(rows))
    v=z>=.5
    return z,dict(actual=len(rows),estimated=len(tracks),omitted=int((v.sum(0)==0).sum()),split=int((v.sum(0)>1).sum()),
                  merged=int((v.sum(1)>1).sum()),extra=int((v.sum(1)==0).sum()))
def verdict(p,z,target,U):
    if p is None:return 'no_band',None
    if p[0]!='found':return p[0],None
    i,S=p[2];g=widths(S,**p[3])
    if target is None:return 'false',g
    if z[i,target]<.5 or sum(z[i]>=.5)!=1:return 'wrong_row',g
    if not U:return 'invisible',g
    def hit(l,r):
        a,b=l;c,d=r
        return 2*(min(b,d)-max(a,c))>=max(b,d)-min(a,c)
    if S[-1][1]<=U[0][0] or U[-1][1]<=S[0][0]:return 'wrong_copy',g
    if not all(hit(S[j],U[j]) for j in (3,4)):return 'wrong_neighbors',g
    if not all(map(hit,S,U)):return 'wrong_extent',g
    return 'ok',g
def sign(x):return int(x>0)-int(x<0)
def decision(values):
    a,b=values
    if a is None or b is None:return 'undefined'
    return ['tie','positive','negative'][sign(b-a)]
def gradepair(items):
    def gap(c,key):return decision([u[c][key] if u[c] else None for u in items])
    allv={c:{m:gap(c,m) for m in ['ratio','center','blank','stroke']} for c in ['truth','guess']}
    a,b=allv['truth'],allv['guess']
    errs={u['result'] for u in items}
    if 'false' in errs:r='false'
    elif items[0]['n']!=1:r='no_unique'
    elif errs-{'ok'}:r=next(k for k in ['wrong_row','wrong_copy','wrong_neighbors','wrong_extent','invisible','no_band','untrained','ambiguous','none'] if k in errs)
    elif 'undefined' in (a['ratio'],b['ratio']):r='invalid_scale'
    elif b['ratio']=='tie':r='tie'
    elif a['ratio']=='tie':r='false_direction'
    elif a['ratio']==b['ratio']:r='correct'
    else:r='reversed'
    return dict(**allv,code=r)
def grade(A,Q,T,Y):
    out={}
    for h,resp in Y.items():
        rec=defaultdict(dict)
        for p,q,v,w in zip(A,Q,T,resp['data'],strict=True):
            m=v['match'];R=v['rows'];z,g=grid(w['tracks'],R)
            if len(m)==1:
                target,k=m[0];U,t=real(p,R[target],k)
                single=w['single'][target] if target<len(w['single']) else None
                known=verdict(single,z[target:target+1],target,U)[0]
            else:U=[];target=None;t=None;known='NA'
            err,b=verdict(w['primary'],z,target,U)
            rec[v['law']][v['side']]=dict(n=len(m),truth=t,result=err,guess=b,known=known,grid=g)
        out[h]={law:dict(pages=[p[0],p[1]],pair=gradepair([p[0],p[1]])) for law,p in rec.items()}
    return out
def tests():
    S=[(10*i,10*i+7) for i in range(8)]
    H=[8]*8;B=[3]*7
    f=lambda S,H:widths(S,H,B)
    assert f(S,H)['ratio']==1
    for c in (2,3):
        q=f([(a*c,b*c) for a,b in S],H)
        assert q['ratio']==1 and q['stroke']==3*c/8
        assert f([(a*c,b*c) for a,b in S],[c*x for x in H])['stroke']==3/8
    assert f([(0,1)]+S[1:],H)['ratio']==1
    assert f([(a,b+4) for a,b in S],H)['ratio'] is None
    assert decision([4,5])!=decision([4/2,5/6])
    assert decision([1,0])=='negative'
