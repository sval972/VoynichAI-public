"""Normalized fixed-length character models for folio-separated development tests."""
from collections import Counter,defaultdict
from bisect import bisect_right
import hashlib,json,math,random

ALPHABET=tuple('abcdefghijklmnopqrstuvxyz')
MODELS=('U','P','M1','M2','M1P')
START='^'

def position_bin(i,length):
    if not 0<=i<length:raise ValueError('Position outside token')
    return (int(i==0),min(2,length-i-1))

def context(model,prefix,length):
    previous=prefix[-1] if prefix else START
    if model=='U':return ()
    if model=='P':return position_bin(len(prefix),length)
    if model=='M1':return (previous,)
    if model=='M2':return (prefix[-2] if len(prefix)>1 else START,previous)
    if model=='M1P':return (previous,*position_bin(len(prefix),length))
    raise ValueError(model)

def seeded(*parts):
    digest=hashlib.sha256('|'.join(map(str,parts)).encode()).digest()
    return random.Random(int.from_bytes(digest[:16],'big'))

def partition(records,folds,evaluation_fold):
    fit=[];evaluation=[]
    for row in records:
        if row['split']!='train':raise ValueError('E005 accepts main-training data only')
        fold=folds[row['folio_group']]
        if fold not in range(5):raise ValueError('Invalid development fold')
        (evaluation if fold==evaluation_fold else fit).append(row)
    if not fit or not evaluation:raise ValueError('Empty fitting or evaluation fold')
    assert not ({r['folio_group'] for r in fit}&{r['folio_group'] for r in evaluation})
    return fit,evaluation

class CharacterModels:
    def __init__(self,tokens,alphabet=ALPHABET,alpha=.5,strength=20):
        self.alphabet=tuple(alphabet);self.alpha=alpha;self.strength=strength
        if not self.alphabet or len(set(self.alphabet))!=len(self.alphabet) or START in self.alphabet:raise ValueError('Invalid alphabet')
        if alpha<=0 or strength<=0:raise ValueError('Smoothing must be positive')
        tokens=list(tokens)
        if not tokens or any(not t or not set(t)<=set(self.alphabet) for t in tokens):raise ValueError('Unsupported/empty token')
        self.unigram=Counter(''.join(tokens));self.tables={m:defaultdict(Counter) for m in MODELS if m!='U'}
        for token in tokens:
            for i,c in enumerate(token):
                for model,table in self.tables.items():table[context(model,token[:i],len(token))][c]+=1
        self.cache={};self.cumulative={}
        self.vocabulary=set(tokens);self.by_length=defaultdict(list)
        for token in tokens:self.by_length[len(token)].append(token)
    def probabilities(self,model,key):
        cache_key=(model,key)
        if cache_key in self.cache:return self.cache[cache_key]
        if model=='U':
            n=sum(self.unigram.values())+self.alpha*len(self.alphabet)
            probs=tuple((self.unigram[c]+self.alpha)/n for c in self.alphabet)
        else:
            if model not in self.tables:raise ValueError(model)
            if model in ['P','M1']:backoff=self.probabilities('U',())
            else:backoff=self.probabilities('M1',(key[-1] if model=='M2' else key[0],))
            counts=self.tables[model].get(key,{})
            n=sum(counts.values())+self.strength
            probs=tuple((counts.get(c,0)+self.strength*b)/n for c,b in zip(self.alphabet,backoff))
        if not math.isclose(math.fsum(probs),1,abs_tol=1e-12) or min(probs)<=0:raise ValueError('Invalid distribution')
        self.cache[cache_key]=probs
        return probs
    def score(self,token,model):
        if not token or not set(token)<=set(self.alphabet):raise ValueError('Invalid token')
        indices={c:i for i,c in enumerate(self.alphabet)}
        probabilities=[self.probabilities(model,context(model,token[:i],len(token)))[indices[c]] for i,c in enumerate(token)]
        return -math.fsum(math.log2(p) for p in probabilities),probabilities
    def generate(self,length,model,rng):
        if length<1:raise ValueError('Positive external length required')
        word=''
        for _ in range(length):
            key=context(model,word,length);cache=(model,key)
            if cache not in self.cumulative:
                probs=self.probabilities(model,key);total=0;cum=[]
                for p in probs:total+=p;cum.append(total)
                cum[-1]=1.0;self.cumulative[cache]=cum
            word+=self.alphabet[bisect_right(self.cumulative[cache],rng.random())]
        return word
    def lexical(self,length,rng):
        if length in self.by_length:return rng.choice(self.by_length[length]),False
        return self.generate(length,'U',rng),True
    def complexity(self,model):
        dependencies={'U':[],'P':['P'],'M1':['M1'],'M2':['M1','M2'],'M1P':['M1','M1P']}[model]
        rows=1+sum(len(self.tables[m]) for m in dependencies)
        return {'context_rows_including_backoff':rows,
          'nonzero_count_cells':len(self.unigram)+sum(len(c) for m in dependencies for c in self.tables[m].values()),
          'nominal_parameter_bound':rows*(len(self.alphabet)-1)}
    def snapshot(self):
        return {'alphabet':self.alphabet,'alpha':self.alpha,'backoff_strength':self.strength,'unigram':dict(self.unigram),
          'context_counts':{m:[{'context':key,'counts':dict(c)} for key,c in sorted(table.items())] for m,table in self.tables.items()},
          'vocabulary_sha256':hashlib.sha256(json.dumps(sorted(self.vocabulary),separators=(',',':')).encode()).hexdigest(),
          'vocabulary_types':len(self.vocabulary),'fitting_tokens':sum(map(len,self.by_length.values()))}
