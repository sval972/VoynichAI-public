"""E009: normalized observable-string models with variable-width latent units."""
from bisect import bisect_right
from collections import Counter,defaultdict
import math
from src.statistics.development_models import START,position_bin

KINDS=('SU','S1P')
class SurfaceModels:
    def __init__(self,tokens,mapper,alpha=.5,strength=20):
        if alpha<=0 or strength<=0:raise ValueError('Positive smoothing required')
        self.mapper=mapper;self.alpha=alpha;self.strength=strength
        self.units=tuple(sorted(mapper.inverse));self.spellings=tuple(mapper.inverse[u] for u in self.units)
        self.widths=tuple(map(len,self.spellings));self.states=(START,*self.units);self.index={u:i for i,u in enumerate(self.units)}
        self.alphabet=set(''.join(self.spellings))
        if set(s for s in self.spellings if len(s)==1)!=self.alphabet:raise ValueError('Every surface character needs a one-character unit')
        self.unigram=Counter();self.tables={'M1':defaultdict(Counter),'S1P':defaultdict(Counter)};tokens=list(tokens)
        if not tokens:raise ValueError('Empty fitting sample')
        for word in tokens:
            units,spans=mapper.encode(word);prev=START
            for u,span in zip(units,spans):
                self.unigram[u]+=1;self.tables['M1'][(prev,)][u]+=1
                self.tables['S1P'][(prev,*position_bin(span['start'],len(word)))][u]+=1;prev=u
        self.vocabulary=set(tokens);self.fitting_tokens=len(tokens)
        self.cache={};self.row_cache={};self.z_cache={};self.score_cache={};self.draw_cache={}
    def distribution(self,kind,key=()):
        cache=(kind,key)
        if cache in self.cache:return self.cache[cache]
        if kind=='SU':
            n=sum(self.unigram.values())+self.alpha*len(self.units)
            ps=tuple((self.unigram[u]+self.alpha)/n for u in self.units)
        elif kind in ['M1','S1P']:
            back=self.distribution('SU') if kind=='M1' else self.distribution('M1',(key[0],))
            counts=self.tables[kind].get(key,{});n=sum(counts.values())+self.strength
            ps=tuple((counts.get(u,0)+self.strength*p)/n for u,p in zip(self.units,back))
        else:raise ValueError('Unknown unit model')
        if min(ps)<=0 or not math.isclose(math.fsum(ps),1,abs_tol=1e-12):raise AssertionError('Invalid unit distribution')
        self.cache[cache]=ps;return ps
    def rows(self,kind,i,n):
        if kind not in KINDS:raise ValueError('Unsupported surface model')
        pos=position_bin(i,n);key=(kind,pos)
        if key not in self.row_cache:
            self.row_cache[key]=((self.distribution('SU'),)*len(self.states) if kind=='SU' else
              tuple(self.distribution('S1P',(s,*pos)) for s in self.states))
        return self.row_cache[key]
    def completion(self,kind,n):
        if not isinstance(n,int) or n<1:raise ValueError('Positive decoded length required')
        if kind not in KINDS:raise ValueError('Unsupported surface model')
        key=(kind,n)
        if key in self.z_cache:return self.z_cache[key]
        z=[None]*n+[(1.,)*len(self.states)]
        for i in range(n-1,-1,-1):
            future=[z[i+w][u+1] if i+w<=n else 0. for u,w in enumerate(self.widths)]
            rows=self.rows(kind,i,n)
            if kind=='SU':z[i]=(math.fsum(p*f for p,f in zip(rows[0],future)),)*len(self.states)
            else:z[i]=tuple(math.fsum(p*f for p,f in zip(probs,future)) for probs in rows)
        if not 0<z[0][0]<=1+1e-12:raise AssertionError('Invalid length normalization')
        self.z_cache[key]=z;return z
    def score(self,word,kind):
        if not word or not set(word)<=self.alphabet:raise ValueError('Unsupported surface word')
        key=(word,kind)
        if key in self.score_cache:return self.score_cache[key]
        n=len(word);z=self.completion(kind,n);forward=[[0.]*len(self.states) for _ in range(n+1)];forward[0][0]=1.
        paths=[0]*(n+1);paths[0]=1
        for i in range(n):
            rows=self.rows(kind,i,n)
            for u,spelling in enumerate(self.spellings):
                if word.startswith(spelling,i):
                    j=i+len(spelling)
                    forward[j][u+1]+=math.fsum(mass*rows[s][u] for s,mass in enumerate(forward[i]) if mass)
                    paths[j]+=paths[i]
        numerator=math.fsum(forward[n]);normalizer=z[0][0];prob=numerator/normalizer
        canonical_units,spans=self.mapper.encode(word);canonical=1.;prev=0
        for u,span in zip(canonical_units,spans):
            j=self.index[u];canonical*=self.rows(kind,span['start'],n)[prev][j];prev=j+1
        if not 0<canonical<=numerator*(1+1e-12) or not 0<prob<=1+1e-12:raise AssertionError('Invalid surface mass')
        detail={'surface_probability':prob,'preimage_mass':numerator,'length_normalizer':normalizer,'canonical_mass':canonical,
          'canonical_preimage_share':canonical/numerator,'preimage_count':paths[n]}
        result=(-math.log2(prob),detail);self.score_cache[key]=result;return result
    def conditional(self,kind,n,i,prev_index):
        z=self.completion(kind,n);rows=self.rows(kind,i,n)
        weights=tuple(p*z[i+w][j+1]/z[i][prev_index] if i+w<=n else 0. for j,(p,w) in enumerate(zip(rows[prev_index],self.widths)))
        if not math.isclose(math.fsum(weights),1,abs_tol=1e-11):raise AssertionError('Conditional generation not normalized')
        return weights
    def generate(self,n,kind,rng):
        self.completion(kind,n);i=0;prev=0;units=[];parts=[]
        while i<n:
            key=(kind,n,i,prev)
            if key not in self.draw_cache:
                total=0.;cdf=[]
                for p in self.conditional(kind,n,i,prev):total+=p;cdf.append(total)
                # Prevent tiny rounding errors from selecting an overshooting trailing zero-weight unit.
                last=max(j for j,p in enumerate(self.conditional(kind,n,i,prev)) if p>0)
                for j in range(last,len(cdf)):cdf[j]=1.
                self.draw_cache[key]=cdf
            j=bisect_right(self.draw_cache[key],rng.random());units.append(self.units[j]);parts.append(self.spellings[j])
            i+=self.widths[j];prev=j+1
        assert i==n
        return ''.join(parts),units
    def complexity(self,kind):
        deps=[] if kind=='SU' else ['M1','S1P']
        rows=1+sum(len(self.tables[d]) for d in deps)
        return {'unit_inventory':len(self.units),'context_rows_including_backoff':rows,
          'nonzero_count_cells':len(self.unigram)+sum(len(v) for d in deps for v in self.tables[d].values()),
          'nominal_parameter_bound':rows*(len(self.units)-1)}
    def snapshot(self):
        return {'units':self.units,'spellings':self.spellings,'alpha':self.alpha,'backoff_strength':self.strength,
          'unigram':dict(self.unigram),'context_counts':{m:[{'context':k,'counts':dict(v)} for k,v in sorted(t.items())] for m,t in self.tables.items()},
          'fitting_tokens':self.fitting_tokens,'vocabulary_types':len(self.vocabulary)}
