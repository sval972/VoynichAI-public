"""E011 first-character conditional hierarchy; preserved M2P inside tokens."""
import math
from collections import Counter,defaultdict
from bisect import bisect_right
from src.statistics.joint_models import JointModels,joint_context
from src.statistics.development_models import ALPHABET
KINDS=('M2P','CTX','EDGE_EVA','EDGE_STA')
CANDIDATES=KINDS[1:]

def context_key(previous,length,index,total):
    if not previous or length<1 or not 1<=index<total:raise ValueError('Invalid non-initial context')
    role='second' if index==1 else ('last' if index==total-1 else 'middle')
    return (min(3,len(previous)),min(3,length),role)

class BoundaryModels:
    def __init__(self,loci,mapper,alphabet=ALPHABET,alpha=.5,strength=20):
        loci=list(loci)
        if not loci or any(not line for line in loci):raise ValueError('Empty fitting loci')
        self.base=JointModels([t for line in loci for t in line],alphabet,alpha,strength)
        self.mapper=mapper;self.alphabet=tuple(alphabet);self.strength=strength;self.cache={};self.units={};self.cumulative={}
        self.tables={kind:defaultdict(Counter) for kind in CANDIDATES}
        for line in loci:
            for j in range(1,len(line)):
                previous,word=line[j-1],line[j];key=context_key(previous,len(word),j,len(line))
                self.tables['CTX'][key][word[0]]+=1
                self.tables['EDGE_EVA'][(*key,previous[-1])][word[0]]+=1
                self.tables['EDGE_STA'][(*key,self.last_unit(previous))][word[0]]+=1
    def last_unit(self,word):
        if word not in self.units:self.units[word]=self.mapper.encode(word)[0][-1]
        return self.units[word]
    def first(self,kind,previous,length,index,total):
        if kind not in KINDS or length<1 or not 0<=index<total:raise ValueError('Invalid prediction context')
        if (index==0)!=(previous is None):raise ValueError('Previous token/locus position mismatch')
        baseline=self.base.probabilities('M2P',joint_context('',length))
        if kind=='M2P' or index==0:return baseline,{'context':None,'count':None,'context_control_count':None,'backoff':False}
        key=context_key(previous,length,index,total)
        if kind!='CTX':key=(*key,previous[-1] if kind=='EDGE_EVA' else self.last_unit(previous))
        ck=kind,key
        if ck not in self.cache:
            controlkey=key[:3];counts0=self.tables['CTX'].get(controlkey,{})
            q0=tuple((counts0.get(c,0)+self.strength*p)/(sum(counts0.values())+self.strength) for c,p in zip(self.alphabet,baseline))
            counts=self.tables[kind].get(key,{})
            ps=q0 if kind=='CTX' else tuple((counts.get(c,0)+self.strength*p)/(sum(counts.values())+self.strength) for c,p in zip(self.alphabet,q0))
            if min(ps)<=0 or not math.isclose(math.fsum(ps),1,abs_tol=1e-12):raise ValueError('Invalid first-character distribution')
            self.cache[ck]=(ps,{'context':list(key),'count':sum(counts.values()),'context_control_count':sum(counts0.values()),'backoff':not bool(counts)})
        return self.cache[ck]
    def score(self,word,kind,previous,index,total):
        bits,detail=self.base.score(word,'M2P');p,context=self.first(kind,previous,len(word),index,total)
        old=detail['character_probabilities'][0];new=p[self.alphabet.index(word[0])]
        # Sum the actual selected probabilities to retain a transparent surface score.
        ps=[new,*detail['character_probabilities'][1:]]
        return -math.fsum(math.log2(x) for x in ps),{'probabilities':ps,'first_nll_bits':-math.log2(new),**context}
    def generate(self,length,kind,previous,index,total,rng):
        first,_=self.first(kind,previous,length,index,total);word=''
        for i in range(length):
            ps=first if i==0 else self.base.probabilities('M2P',joint_context(word,length))
            if ps not in self.cumulative:
                acc=0.;cdf=[]
                for p in ps:acc+=p;cdf.append(acc)
                cdf[-1]=1.;self.cumulative[ps]=cdf
            word+=self.alphabet[bisect_right(self.cumulative[ps],rng.random())]
        return word
    def snapshot(self):
        return {'alphabet':list(self.alphabet),'strength':self.strength,'baseline':self.base.snapshot(),
          'boundary_tables':{kind:[{'context':list(k),'counts':dict(sorted(v.items()))} for k,v in sorted(table.items())] for kind,table in self.tables.items()}}
    def complexity(self,kind):
        base=self.base.complexity('M2P');used=[] if kind=='M2P' else (['CTX'] if kind=='CTX' else ['CTX',kind])
        rows=sum(len(self.tables[k]) for k in used);cells=sum(len(v) for k in used for v in self.tables[k].values())
        return {**base,'extra_context_rows':rows,'extra_nonzero_cells':cells,'extra_nominal_parameter_bound':rows*(len(self.alphabet)-1),
          'combined_nominal_parameter_bound':base['total_nominal_parameter_bound']+rows*(len(self.alphabet)-1)}
