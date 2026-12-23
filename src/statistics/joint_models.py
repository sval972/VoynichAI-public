"""E006 normalized character/whole-token mixtures; E005 implementation untouched."""
from collections import Counter,defaultdict
from bisect import bisect_right
import math
from src.statistics.development_models import CharacterModels,ALPHABET,START,position_bin
MODELS=('M1P','M2P','M1P_LEX','M2P_LEX')

def joint_context(prefix,length):
    return (prefix[-2] if len(prefix)>1 else START,prefix[-1] if prefix else START,*position_bin(len(prefix),length))

def mixture_loss(character_bits,lexical_probability,weight=.5):
    if not 0<=weight<1 or not 0<=lexical_probability<=1 or not math.isfinite(character_bits):raise ValueError('Invalid mixture inputs')
    a=math.log2(1-weight)-character_bits
    if lexical_probability==0 or weight==0:return -a
    b=math.log2(weight)+math.log2(lexical_probability);top=max(a,b)
    return -(top+math.log2(2**(a-top)+2**(b-top)))

class JointModels(CharacterModels):
    def __init__(self,tokens,alphabet=ALPHABET,alpha=.5,strength=20):
        tokens=list(tokens);super().__init__(tokens,alphabet,alpha,strength)
        self.tables['M2P']=defaultdict(Counter)
        for token in tokens:
            for i,c in enumerate(token):self.tables['M2P'][joint_context(token[:i],len(token))][c]+=1
        self.lexical_counts=Counter(tokens);self.scored={}
    def probabilities(self,model,key):
        if model!='M2P':return super().probabilities(model,key)
        ck=(model,key)
        if ck not in self.cache:
            backoff=super().probabilities('M1P',key[1:]);counts=self.tables['M2P'].get(key,{})
            n=sum(counts.values())+self.strength
            ps=tuple((counts.get(c,0)+self.strength*b)/n for c,b in zip(self.alphabet,backoff))
            if not math.isclose(math.fsum(ps),1,abs_tol=1e-12) or min(ps)<=0:raise ValueError('Invalid probability')
            self.cache[ck]=ps
        return self.cache[ck]
    def character_score(self,token,kind):
        if kind=='M1P':return super().score(token,kind)
        if kind!='M2P' or not token or not set(token)<=set(self.alphabet):raise ValueError('Invalid character scoring request')
        ps=[self.probabilities(kind,joint_context(token[:i],len(token)))[self.alphabet.index(c)] for i,c in enumerate(token)]
        return -math.fsum(math.log2(p) for p in ps),ps
    def score(self,token,kind):
        if kind not in MODELS:raise ValueError(kind)
        key=(token,kind)
        if key in self.scored:return self.scored[key]
        base=kind.removesuffix('_LEX');bits,ps=self.character_score(token,base)
        present=len(token) in self.by_length
        lexical=self.lexical_counts.get(token,0)/len(self.by_length[len(token)]) if present else 0.
        weight=.5 if kind.endswith('_LEX') and present else 0.
        loss=mixture_loss(bits,lexical,weight)
        detail={'character_model':base,'character_nll_bits':bits,'character_probabilities':ps,
          'lexical_probability':lexical,'lexical_weight':weight,'missing_fitting_length':not present}
        self.scored[key]=(loss,detail);return loss,detail
    def character_generate(self,length,kind,rng):
        if kind=='M1P':return super().generate(length,kind,rng)
        if kind!='M2P' or length<1:raise ValueError('Invalid generation request')
        word=''
        for _ in range(length):
            key=joint_context(word,length);ck=(kind,key)
            if ck not in self.cumulative:
                total=0.;cum=[]
                for p in self.probabilities(kind,key):total+=p;cum.append(total)
                cum[-1]=1.;self.cumulative[ck]=cum
            word+=self.alphabet[bisect_right(self.cumulative[ck],rng.random())]
        return word
    def draw(self,length,kind,rng):
        if length<1:raise ValueError('Positive external length required')
        if kind=='LEX':
            word,fb=super().lexical(length,rng)
            return word,fb,'U_fallback' if fb else 'lexical'
        if kind not in MODELS:raise ValueError(kind)
        base=kind.removesuffix('_LEX')
        if kind.endswith('_LEX'):
            if length not in self.by_length:return self.character_generate(length,base,rng),True,'character_fallback'
            if rng.random()<.5:return rng.choice(self.by_length[length]),False,'lexical'
        return self.character_generate(length,base,rng),False,'character'
    def complexity(self,kind):
        base=kind.removesuffix('_LEX');c=super().complexity('M1P')
        if base=='M2P':
            c['context_rows_including_backoff']+=len(self.tables['M2P'])
            c['nonzero_count_cells']+=sum(len(v) for v in self.tables['M2P'].values())
            c['nominal_parameter_bound']=c['context_rows_including_backoff']*(len(self.alphabet)-1)
        lex=len(self.lexical_counts) if kind.endswith('_LEX') else 0
        bound=sum(len(set(ts))-1 for ts in self.by_length.values()) if lex else 0
        c.update({'lexical_nonzero_cells':lex,'lexical_parameter_bound':bound,'total_nominal_parameter_bound':c['nominal_parameter_bound']+bound})
        return c
    def snapshot(self):
        s=super().snapshot();s['lexical_counts']=dict(sorted(self.lexical_counts.items()));s['mixture_weight']=.5
        return s
