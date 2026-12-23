from collections import defaultdict
from fractions import Fraction as F
from math import exp,log

def enumerate_paths(word,units,bound,rules,background,weights):
    stack=[(0,'',F(1),(),())];out={};paths=0
    while stack:
        i,raw,p,contexts,choices=stack.pop()
        if i==len(word):
            if raw not in out:out[raw]=[F(),defaultdict(F),defaultdict(F),defaultdict(F)]
            row=out[raw];row[0]+=p;paths+=1
            for context in contexts:row[1][context]+=p
            for kind,k in choices:row[2 if kind=='R' else 3][k]+=p
            continue
        remaining=min(bound,len(word)-i);available=tuple(k for k,(spelling,unit) in enumerate(rules) if word.startswith(spelling,i));context=(remaining,available)
        den=1+len(units)*remaining*background+sum(weights[k] for k in available)
        stack.append((i+1,raw+word[i],p/den,contexts+(context,),choices))
        for u,unit in enumerate(units):
            for length in range(1,remaining+1):stack.append((i+length,raw+unit,p*background/den,contexts+(context,),choices+(('B',u*bound+length-1),)))
        for k in available:
            spelling,unit=rules[k];stack.append((i+len(spelling),raw+unit,p*weights[k]/den,contexts+(context,),choices+(('R',k),)))
    return out,paths

def mixture(prior,refs,raw,R,B):
    z=sum((p*refs[w][raw][0] for w,p in prior if raw in refs[w]),F());contexts=defaultdict(F);rules=[F()]*R;background=[F()]*B;posterior={};conditional={}
    for word,p in prior:
        if raw not in refs[word]:continue
        q,c,r,b=refs[word][raw];posterior[word]=p*q/z;conditional[word]=q
        for ctx,n in c.items():contexts[ctx]+=p*n/z
        for k,n in r.items():rules[k]+=p*n/z
        for k,n in b.items():background[k]+=p*n/z
    return z,posterior,conditional,dict(contexts),rules,background

def expectation(prior,counts,case,theta):
    R=len(theta);B=len(case['units'])*2
    refs={w:enumerate_paths(w,case['units'],2,case['rules'],case['background'],[exp(t) for t in theta])[0] for w,p in prior};ll=0.;contexts=defaultdict(float);chosen=[0.]*R;records={}
    for raw,n in counts.items():
        ref=mixture(prior,refs,raw,R,B);z,post,q,c,r,b=ref;ll+=float(n)*log(float(z))
        for ctx,value in c.items():contexts[ctx]+=float(n)*float(value)
        for k,value in enumerate(r):chosen[k]+=float(n)*float(value)
        records[raw]=ref
    return ll,ll-sum(t*t for t in theta)/2,dict(contexts),chosen,records
