"""Internal independent saved-receipt check. No database, training or source calls."""
import sys,math,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from statistics import mean
from itertools import combinations
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rc_frame as f
def signs(E,y):
    if not E:return None
    parts=[]
    for L in E.values():
        coef=Counter(i for i,j in L)
        coef.subtract(Counter(j for i,j in L))
        base=sum(n for k,n in coef.items() if y[k]==1)
        vals=[n for k,n in coef.items() if y[k]==-1]
        parts.append([F(base+x,len(L)) for x in (sum(w for w in vals if w<0),sum(w for w in vals if w>0),0,sum(vals),F(sum(vals),2))])
    return list(map(mean,zip(*parts)))
def verify(M,Y):
    score=f.load('score')
    B=defaultdict(list);S=[]
    for k,row in enumerate(M):
        t=row['text']
        for i in range(4,len(t)-3):
            s=t[i-4:i+4]
            B[s].append(len(S))
            S.append((row['sheet'],int(i in row['cuts']),k,i))
    E=defaultdict(list)
    for s,ids in B.items():
        for i,j in combinations(ids,2):
            if S[i][0]!=S[j][0] and S[i][1]!=S[j][1]:E[s].append((i,j) if S[i][1] else (j,i))
    assert len(E)==151 and len(S)==len(Y)
    ref=score['reference']
    assert signs(E,Y)==list(map(F,score['table']['main']['values']))
    failures=set()
    for k,t in score['drop'].items():
        field,key=k.split('/')
        def member(s,i):
            h=S[i][0]
            return dict(sheet=h,gathering=h.split('-')[0],middle=s[3:5])[field]==key
        z=defaultdict(list)
        for s,L in E.items():
            for i,j in L:
                if not member(s,i) and not member(s,j):z[s].append((i,j))
        labels=signs(z,Y)
        assert labels==(list(map(F,t['values'])) if t else None)
        if not labels or labels[0]<=0:failures.add(field)
    for k in ('sheet','gathering','middle'):assert score['tests'][k]==(k not in failures)
    # Recreate the random index maps instead of shuffling answers. Regroup the pair sums.
    strata=defaultdict(list)
    for s in sorted(B):strata[len(B[s])].append(s)
    n=999;den=math.lcm(*map(len,E.values()))
    num=np.zeros(n,dtype=np.int64)
    changed=np.zeros(n,dtype=int)
    allchg=changed.copy()
    flat=np.array(Y)
    for size,keys in strata.items():
        if size==1:continue
        seed=int.from_bytes(hashlib.sha256(repr(('E2427','shuffle','development',size)).encode()).digest(),'big')
        stream=np.random.default_rng(seed)
        idx=np.array([B[s] for s in keys])
        for start in range(0,n,32):
            batch=slice(start,start+32)
            order=stream.permuted(np.broadcast_to(idx,(min(n-start,32),*idx.shape)),axis=-1)
            labels=flat[order]
            allchg[batch]+=(labels!=flat[idx]).sum(axis=(1,2))
            for j,s in enumerate(keys):
                if s not in E:continue
                t=labels[:,j]
                changed[batch]+=(t!=flat[idx[j]]).sum(axis=1)
                m={k:v for v,k in enumerate(B[s])}
                for l,r in E[s]:
                    num[batch]+=((t[:,m[l]]==1).astype(int)-(t[:,m[r]]!=0))*(den//len(E[s]))
    assert ref['scores']==num.tolist() and ref['denominator']==den*len(E)
    assert ref['changes']==changed.tolist() and ref['all_changes']==allchg.tolist()
    v=F(score['table']['main']['values'][0])
    assert ref['wins']==sum(F(i,ref['denominator'])<v for i in ref['scores'])
    assert ref['ties']==sum(F(i,ref['denominator'])==v for i in ref['scores'])
    assert score['passed']==all(score['tests'].values())
    print('saved reference, exact coefficients and omissions passed')
def conflict(M,Y):
    z=f.load('conflicts')
    t=[]
    for r,row in enumerate(M):
        for i in range(4,len(row['text'])-3):
            t.append((row['text'][i-4:i+4],row['sheet'],r,int(i in row['cuts'])))
    for name,fn in [('joint',lambda j,y:y if y==t[j][3] else -1),('IT',lambda j,y:t[j][3]),
                    ('IT_available',lambda j,y:t[j][3] if y>=0 else -1),('ZL',lambda j,y:y)]:
        bag=defaultdict(list)
        for j,y in enumerate(Y):
            v=fn(j,y)
            if v>=0:bag[t[j][0]].append(v)
        assert z[name]['all']==[sum(map(len,bag.values())),sum(min(v.count(0),v.count(1)) for v in bag.values()),
                                sum(len(set(v))==2 for v in bag.values())]
    B=defaultdict(list)
    for i,(s,h,r,y) in enumerate(t):
        if y==Y[i]:B[s].append(i)
    pairs={(i,j) for L in B.values() for i,j in combinations(L,2) if Y[i]!=Y[j] and t[i][1]!=t[j][1]}
    site=z['site']
    assert len({i for x in site[1] for i in x})==2*site[0] and all(tuple(sorted(x)) in pairs for x in site[1])
    for name,k in [('sheet',1),('line',2)]:
        cert=z['certificate'][name]
        E={tuple(sorted((t[i][k],t[j][k]))) for i,j in pairs}
        assert len(E)==cert['edges'] and all(tuple(e) in E for e in cert['match'])
        assert len(set(sum(cert['match'],[])))==cert['n']*2
        V=set(sum(map(list,E),[]));A=set(cert['barrier'])
        labels={v:v for v in V-A}
        for i,j in E:
            if i in A or j in A:continue
            left,right=labels[i],labels[j]
            for v in labels:
                if labels[v]==left:labels[v]=right
        assert len(A)+sum(n//2 for n in Counter(labels.values()).values())==cert['n']
    print('exception counts and matching certificates passed')
if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):raise RuntimeError
    f.verify('lock');f.verify('admission')
    r=f.load('frame');Y=f.load('answers')['Z']
    if sys.argv[1:] == ['score']:verify(r,Y)
    elif sys.argv[1:]==['conflicts']:conflict(r,Y)
    else:raise ValueError
