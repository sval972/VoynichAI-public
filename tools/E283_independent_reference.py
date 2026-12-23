"""Signature grouping for independent per-word wildcard arithmetic."""
from collections import defaultdict
from itertools import product
from tools.E282_independent_word_reference import prepare,word_statistics

def signature(raw,word):
    return tuple(sum(1<<j for j,c in enumerate(raw) if c==letter) for letter in word)

def grouped(raw,prior,words):
    groups={}
    for word in words:
        key=signature(raw,word)
        if key not in groups:groups[key]=dict(representative=word,members=[],prior=0.)
        g=groups[key];g['members'].append(word);g['prior']+=prior[word]
    return tuple(groups.values())

def likelihood(raw,word,prepared):
    units,bound,weights,den=prepared;n,m=len(word),len(raw)
    matches=[tuple((u,len(unit)) for u,unit in enumerate(units) if raw.startswith(unit,j)) for j in range(m)]
    table=[[0.]*(m+1) for _ in range(n+1)];table[n][m]=1.
    for i in range(n-1,-1,-1):
        remaining=min(bound,n-i)
        for j in range(m-1,-1,-1):
            total=table[i+1][j+1] if word[i]==raw[j] else 0.
            for u,size in matches[j]:
                for k in range(1,remaining+1):total+=weights[u*bound+k-1]*table[i+k][j+size]
            table[i][j]=total/den[remaining]
    return table[0][0]

def observation(raw,groups,prepared,moments=False):
    z=0.;MM=defaultdict(float);CC=[0.]*len(prepared[2]);references=[]
    for group in groups:
        if moments:q,m,c=word_statistics(raw,group['representative'],prepared)
        else:q=likelihood(raw,group['representative'],prepared);m={};c=[]
        assert q>0
        mass=group['prior']*q;z+=mass;references.append((group,q))
        for r,n in m.items():MM[r]+=mass*n
        for k,n in enumerate(c):CC[k]+=mass*n
    if z:
        return z,{r:n/z for r,n in MM.items()},[n/z for n in CC],references
    return 0.,{},CC,references

def fixtures():
    words=[''.join(x) for n in range(6) for x in product('ab',repeat=n)];checks=0;equivalence=0
    for units in [('x','xy'),('a','aa'),('ü','xy')]:
        for theta in [[0.]*4,[.3,-.4,.1,.5]]:
            prepared=prepare(units,2,theta)
            for raw in ['','x','ax','xa','xx','üx','abx','aaxx']:
                seen={}
                for word in words:
                    q,m,c=word_statistics(raw,word,prepared);assert abs(likelihood(raw,word,prepared)-q)<1e-10;checks+=1
                    key=signature(raw,word)
                    if key in seen:
                        qr,mr,cr=seen[key];assert abs(q-qr)<1e-10 and set(m)==set(mr)
                        assert all(abs(m[r]-n)<1e-10 for r,n in mr.items()) and all(abs(a-b)<1e-10 for a,b in zip(c,cr));equivalence+=1
                    else:seen[key]=(q,m,c)
    return dict(likelihood_checks=checks,same_signature_probability_moment_checks=equivalence)
