"""Memory-bounded forms of the established E2194 finite-alphabet span laws."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import accumulate
from math import log2
import numpy as np
from tools import E2194_span as original

class SparseRows:
    def __init__(self,law):
        self.law=law

    def __getitem__(self,key):
        if len(key)==2:
            return self.law.row(*key)
        a,b,c=key
        return self.law.row(a,b)[c]

class SparseSignLaw:
    """The identical categorical backoff formula, with bounded row caches."""
    def __init__(self,lines,alphabet,audit=False):
        self.alphabet=tuple(alphabet)
        assert self.alphabet and len(set(self.alphabet))==len(self.alphabet)
        assert all(isinstance(c,str) and len(c)==1 and not 0xd800<=ord(c)<=0xdfff for c in self.alphabet)
        self.index={c:i for i,c in enumerate(self.alphabet)}
        self.start=len(self.alphabet)
        self.total=np.zeros(self.start,dtype=np.int64)
        self.mono=defaultdict(Counter)
        self.tri=defaultdict(Counter)
        for text in lines:
            tape=[self.start,self.start]+[self.index[c] for c in text]
            if audit:
                for j in range(2,len(tape)):
                    a,b,c=tape[j-2:j+1]
                    self.total[c]+=1
                    self.mono[b][c]+=1
                    self.tri[a,b][c]+=1
            else:
                self.total+=np.bincount(tape[2:],minlength=self.start)
                for (a,b,c),count in Counter(zip(tape,tape[1:],tape[2:])).items():
                    self.mono[b][c]+=count
                    self.tri[a,b][c]+=count
        self.count=int(self.total.sum())
        self.background=(self.total+1)/(self.count+self.start)
        self.p=SparseRows(self)

    @lru_cache(maxsize=512)
    def first(self,b):
        counts=self.mono.get(b,{})
        values=20*self.background.copy()
        for c,n in counts.items():
            values[c]+=n
        return values/(sum(counts.values())+20)

    @lru_cache(maxsize=512)
    def row(self,a,b):
        counts=self.tri.get((a,b),{})
        values=20*self.first(b).copy()
        for c,n in counts.items():
            values[c]+=n
        result=values/(sum(counts.values())+20)
        assert result.min()>0 and abs(float(result.sum())-1)<1e-12
        return result

    @lru_cache(maxsize=512)
    def cumulative(self,a,b):
        return tuple(accumulate(self.row(a,b)))

    def path(self,text):
        a=b=self.start
        values=[]
        for char in text:
            c=self.index[char]
            values.append(self.row(a,b)[c])
            a,b=b,c
        return np.array(values,dtype=float)

    def export(self):
        return dict(alphabet=list(self.alphabet),symbols=self.count,unigram=self.total.tolist(),
            mono=[[b,sorted(counts.items())] for b,counts in sorted(self.mono.items())],
            tri=[[a,b,sorted(counts.items())] for (a,b),counts in sorted(self.tri.items())])

def extend_pool(pool,text):
    return (pool+[(c,j+1<len(text)) for j,c in enumerate(text)])[-512:]

def batched_filter(text,q,pool,alphabet,onsets,persistences,bounded):
    """Parallel independent forward filters, preserving each source-address law."""
    onsets=np.asarray(onsets,dtype=float)
    persistences=np.asarray(persistences,dtype=float)
    bounded=np.asarray(bounded,dtype=bool)
    k=len(onsets)
    assert len(persistences)==len(bounded)==k and k and len(text)==len(q)
    assert np.min(onsets)>0 and np.max(onsets)<1 and np.min(persistences)>0 and np.max(persistences)<1
    letters,base_valid=original.pool_arrays(pool,alphabet,False)
    m=len(letters)
    if not m:
        return np.tile(np.log2(q),(k,1))
    index={c:i for i,c in enumerate(alphabet)}
    masks={c:letters==index[c] for c in set(text)}
    _,word_valid=original.pool_arrays(pool,alphabet,True)
    valid=np.where(bounded[:,None],word_valid[None,:],base_valid[None,:])
    free=np.ones(k)
    active=np.zeros((k,m))
    increments=np.empty((k,len(text)))
    for j,(char,probability) in enumerate(zip(text,q,strict=True)):
        copying=(active+free[:,None]*onsets[:,None]/m)*masks[char][None,:]
        fresh=free*(1-onsets)*probability
        following=np.zeros((k,m))
        following[:,1:]=copying[:,:-1]*valid[:,:-1]*persistences[:,None]
        stopped=np.sum(copying*(1-persistences[:,None]*valid),axis=1)
        scale=fresh+stopped+following.sum(axis=1)
        assert np.min(scale)>0 and np.isfinite(scale).all()
        increments[:,j]=np.log2(scale)
        free,active=(fresh+stopped)/scale,following/scale[:,None]
        assert np.max(np.abs(free+active.sum(axis=1)-1))<1e-11
    return increments

def draw_line(length,pool,law,onset,persistence,bounded,rng,audit=False):
    address=None
    a=b=law.start
    output=[]
    if not audit:
        letters,valid=original.pool_arrays(pool,law.alphabet,bounded)
    for _ in range(length):
        if address is None and pool and rng.random()<onset:
            address=rng.randrange(len(pool))
        if address is None:
            pick=rng.choices(range(len(law.alphabet)),cum_weights=law.cumulative(a,b),k=1)[0]
        elif audit:
            char,following=pool[address]
            pick=law.index[char]
            following=following and address+1<len(pool)
            if following and bounded:
                following=char!=" " and pool[address+1][0]!=" "
            address=address+1 if following and rng.random()<persistence else None
        else:
            pick=int(letters[address])
            address=address+1 if valid[address] and rng.random()<persistence else None
        output.append(law.alphabet[pick])
        a,b=b,pick
    return "".join(output)


def audited_batch(text,q,pool,alphabet,onsets,persistences,bounded):
    """Independent column-state forward calculation, normalized before exit."""
    onsets=np.asarray(onsets,dtype=float)
    persistences=np.asarray(persistences,dtype=float)
    bounded=np.asarray(bounded,dtype=bool)
    k=len(onsets)
    assert len(persistences)==len(bounded)==k and len(text)==len(q)
    codes,valid=original.pool_arrays(pool,alphabet,False)
    m=len(codes)
    if not m:
        return np.tile(np.log2(q),(k,1))
    _,word_valid=original.pool_arrays(pool,alphabet,True)
    valid=np.where(bounded[None,:],word_valid[:,None],valid[:,None])
    index={char:i for i,char in enumerate(alphabet)}
    states=np.zeros((m+1,k))
    states[0]=1.
    increments=np.empty((k,len(text)))
    for j,char in enumerate(text):
        free=states[0]
        copies=(states[1:]+free[None,:]*onsets[None,:]/m)*(codes==index[char])[:,None]
        fresh=free*(1-onsets)*q[j]
        emitted=copies.sum(axis=0)
        continuation=copies*valid*persistences[None,:]
        scales=fresh+emitted
        following=np.zeros_like(states)
        following[0]=fresh+emitted-continuation.sum(axis=0)
        following[2:]=continuation[:-1]
        assert np.min(scales)>0 and np.isfinite(scales).all() and np.min(following)>=-1e-14
        states=following/scales[None,:]
        assert np.max(np.abs(states.sum(axis=0)-1))<1e-11
        increments[:,j]=np.log2(scales)
    return increments
