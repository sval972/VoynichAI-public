"""Per-word sparse-rule suffix/prefix arithmetic; no producer kernels."""
from collections import defaultdict
from math import exp

def available(word,rules):
    return tuple(tuple(k for k,(spelling,unit) in enumerate(rules) if word.startswith(spelling,i)) for i in range(len(word)))

def grouped(raw,prior,words,rules):
    groups={}
    for word in words:
        masks=available(word,rules);literal=tuple(sum(1<<j for j,c in enumerate(raw) if c==letter) for letter in word);key=(literal,masks)
        if key not in groups:groups[key]=dict(word=word,masks=masks,members=[],prior=0.)
        group=groups[key];group['members'].append(word);group['prior']+=prior[word]
    return tuple(groups.values())

def prepare(units,bound,rules,background,theta):
    return tuple(units),bound,tuple(tuple(r) for r in rules),float(background),tuple(exp(t) for t in theta)

def word_statistics(raw,word,masks,prepared,moments=False):
    units,bound,rules,epsilon,weights=prepared;n,m=len(word),len(raw)
    matches=[tuple((u,len(unit)) for u,unit in enumerate(units) if raw.startswith(unit,j)) for j in range(m)]
    rule_matches=[tuple(k for k,(spelling,unit) in enumerate(rules) if raw.startswith(unit,j)) for j in range(m)]
    den=[1+len(units)*min(bound,n-i)*epsilon+sum(weights[k] for k in masks[i]) for i in range(n)]
    back=[[0.]*(m+1) for _ in range(n+1)];back[n][m]=1.
    for i in range(n-1,-1,-1):
        remaining=min(bound,n-i)
        for j in range(m-1,-1,-1):
            value=back[i+1][j+1] if raw[j]==word[i] else 0.
            for u,size in matches[j]:value+=epsilon*sum(back[i+k][j+size] for k in range(1,remaining+1))
            for k in rule_matches[j]:
                if k in masks[i]:value+=weights[k]*back[i+len(rules[k][0])][j+len(rules[k][1])]
            back[i][j]=value/den[i]
    q=back[0][0]
    if not moments:return q,{},[],[]
    if not q:return 0.,{},[0.]*len(rules),[0.]*(len(units)*bound)
    if q<1e-280:raise FloatingPointError('independent positive word probability below floor')
    front=[[0.]*(m+1) for _ in range(n+1)];front[0][0]=1.;contexts=defaultdict(float);chosen=[0.]*len(rules);background=[0.]*(len(units)*bound)
    for i in range(n):
        remaining=min(bound,n-i)
        for j in range(m):
            p=front[i][j]
            if not p or not back[i][j]:continue
            contexts[remaining,masks[i]]+=p*back[i][j]/q
            if raw[j]==word[i] and back[i+1][j+1]:front[i+1][j+1]+=p/den[i]
            for u,size in matches[j]:
                for length in range(1,remaining+1):
                    if not back[i+length][j+size]:continue
                    flow=p*epsilon/den[i];front[i+length][j+size]+=flow;background[u*bound+length-1]+=flow*back[i+length][j+size]/q
            for k in rule_matches[j]:
                if k not in masks[i]:continue
                ni,nj=i+len(rules[k][0]),j+len(rules[k][1])
                if not back[ni][nj]:continue
                flow=p*weights[k]/den[i];front[ni][nj]+=flow;chosen[k]+=flow*back[ni][nj]/q
    assert abs(front[n][m]-q)<1e-12
    return q,dict(contexts),chosen,background

def observation(raw,groups,prepared,moments=False):
    R=len(prepared[2]);K=len(prepared[0])*prepared[1];z=0.;contexts=defaultdict(float);chosen=[0.]*R;background=[0.]*K;references=[]
    for group in groups:
        q,c,r,b=word_statistics(raw,group['word'],group['masks'],prepared,moments);assert q>0
        mass=group['prior']*q;z+=mass;references.append((group,q))
        for ctx,n in c.items():contexts[ctx]+=mass*n
        for k,n in enumerate(r):chosen[k]+=mass*n
        for k,n in enumerate(b):background[k]+=mass*n
    if z:return z,{ctx:n/z for ctx,n in contexts.items()},[n/z for n in chosen],[n/z for n in background],references
    return 0.,{},chosen,background,references

def fixtures():
    from tools.E285_control_spec import CASES,WORDS
    from tools.E285_independent_reference import enumerate_paths
    from math import log
    from fractions import Fraction as F
    checks=0
    for case in CASES:
        prepared=prepare(case['units'],2,case['rules'],case['background'],[log(float(w)) for w in case['weights']])
        for word in WORDS:
            refs,n=enumerate_paths(word,case['units'],2,case['rules'],case['background'],case['weights'])
            for raw,(q,c,r,b) in refs.items():
                actual,cc,rr,bb=word_statistics(raw,word,available(word,case['rules']),prepared,True)
                assert abs(actual-float(q))<1e-10 and set(cc)==set(c) and all(abs(cc[k]-float(n/q))<1e-10 for k,n in c.items())
                assert all(abs(n-float(r.get(k,F())/q))<1e-10 for k,n in enumerate(rr)) and all(abs(n-float(b.get(k,F())/q))<1e-10 for k,n in enumerate(bb));checks+=1
    return checks
