"""Independent suffix recurrences and literal source-count reconstruction."""
from collections import Counter,defaultdict
from functools import lru_cache
from fractions import Fraction as F
from math import exp

def exact_q(raw,word,markers,weights):
    choices={}
    for i,c in enumerate(word):
        active=[k for k,e in enumerate(markers) if word.startswith(e[1],i)];den=F(1)+sum((weights[k] for k in active),F())
        choices[i]=[(1,c,F(1)/den)]+[(len(markers[k][1]),markers[k][2],weights[k]/den) for k in active]
    @lru_cache(None)
    def suffix(i,j):
        if i==len(word):return F(j==len(raw))
        return sum((p*suffix(i+n,j+len(emitted)) for n,emitted,p in choices[i] if raw.startswith(emitted,j)),F())
    return suffix(0,0)

def float_stats(raw,word,markers,theta,moments=False):
    weights=[exp(t) for t in theta];choices={}
    for i,c in enumerate(word):
        mask=tuple(k for k,e in enumerate(markers) if word.startswith(e[1],i));den=1+sum(weights[k] for k in mask)
        choices[i]=(mask,[(None,1,c,1/den)]+[(k,len(markers[k][1]),markers[k][2],weights[k]/den) for k in mask])
    @lru_cache(None)
    def suffix(i,j):
        if i==len(word):return (float(j==len(raw)),{}, {})
        mask,events=choices[i];q=0.;mm=defaultdict(float);cc=defaultdict(float)
        for k,n,out,p in events:
            if not raw.startswith(out,j):continue
            child,cm,cs=suffix(i+n,j+len(out));q+=p*child
            if moments:
                mm[mask]+=p*child
                if k is not None:cc[k]+=p*child
                for a,v in cm.items():mm[a]+=p*v
                for a,v in cs.items():cc[a]+=p*v
        return q,dict(mm),dict(cc)
    q,m,c=suffix(0,0)
    return q,({k:v/q for k,v in m.items() if v} if q else {}),({k:v/q for k,v in c.items() if v} if q else {})

def preimages(raw,markers,alphabet):
    states=[set() for _ in range(len(raw)+1)];states[-1]={''};total=1
    for i in reversed(range(len(raw))):
        branches=[]
        if raw[i] in alphabet:branches.append((1,raw[i]))
        for _,consumed,emitted in markers:
            if all(c in alphabet for c in consumed) and raw.startswith(emitted,i):branches.append((len(emitted),consumed))
        for n,expanded in branches:states[i].update(expanded+suffix for suffix in states[i+n])
        total+=len(states[i])
    return sorted(states[0])

def source_model(word_counts):
    alphabet=set(''.join(word_counts));counts=defaultdict(Counter)
    for word,n in word_counts.items():
        history=(None,None)
        for token in (*word,None):counts[history][token]+=n;history=(history[1],token)
    lexical_den=F(sum(word_counts.values()))+F(len(word_counts),2)
    def probability(word):
        if any(c not in alphabet for c in word):return F()
        history=(None,None);p=F(1)
        for token in (*word,None):
            row=counts.get(history,{});p*=F(10*row.get(token,0)+1,10*sum(row.values())+len(alphabet)+1);history=(history[1],token)
        return p/10+(F(9,10)*(word_counts[word]+F(1,2))/lexical_den if word in word_counts else F())
    return alphabet,probability
