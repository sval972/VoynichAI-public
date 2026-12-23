"""E1121 stopped spelling comparator with the frozen mixture's q-event masses."""
import json
from math import log,isfinite,fsum
from fractions import Fraction as F
from src.statistics.productive_q_words import WordPrior,START
ROLE='ALL'
def validate_original(line,model,fold):
    if line['fold']!=fold or line['group'] in model['fit_groups'] or line['group'] not in model['evaluation_groups']:
        raise ValueError('Original evaluation/fitting isolation required')
    if line['source_index'] not in model['evaluation_source_indices']:raise ValueError('Original source index absent from frozen evaluation')
    words=[tuple(w) for w in line['words']];stream=tuple(u for w in words for u in w);cuts=[];n=0
    for w in words[:-1]:n+=len(w);cuts.append(n)
    if tuple(line['stream'])!=stream or list(line['cuts'])!=cuts or line['n_words']!=len(words) or line['n_gaps']!=len(stream)-1:
        raise ValueError('Original complete word/cut/stream identity mismatch')
    return True
class LMOnlyMask:
    def __init__(self,word_snapshot):
        self.alphabet=tuple(word_snapshot['alphabet']);self.q=word_snapshot['q'];self.y=word_snapshot['y']
        if self.q!='q' or self.y!='y':raise ValueError('Unchanged E1120 diagnostics required')
        records=[]
        for row in word_snapshot['prior']['words']:
            for w,n in row['entries']:records.extend([(tuple(w),row['role'])]*n)
        self.prior=WordPrior(records,self.alphabet,self.q);self.lm=self.prior.lm
        if json.loads(json.dumps(self.prior.snapshot()))!=json.loads(json.dumps(word_snapshot['prior'])):raise ValueError('Frozen prior count reconstruction mismatch')
        self.mix_mass=self.prior.first_mass(ROLE)
        if str(self.mix_mass)!=word_snapshot['first_q_mass']:raise ValueError('Frozen mixture first-q mass mismatch')
        units,ps=self.lm.initial(ROLE);self.lm_mass=sum((p for u,p in zip(units,ps) if u==self.q),F(0))
        self.targets={None:self.mix_mass,False:F(word_snapshot['adjusted_q']['False']),True:F(word_snapshot['adjusted_q']['True'])}
        if not 0<self.lm_mass<1 or any(not 0<p<1 for p in self.targets.values()):raise ValueError('Positive q/not-q support required')
        self.first={u:log(float(p)) for u,p in zip(units,ps)};self.rows={}
        self.factors={(b,flag):log(float(p/self.lm_mass if flag else (1-p)/(1-self.lm_mass))) for b,p in self.targets.items() for flag in (False,True)}
    def row(self,state):
        state=tuple(state)
        if state not in self.rows:self.rows[state]={u:log(float(p)) for u,p in zip(self.lm.options,self.lm.row(ROLE,state))}
        return self.rows[state]
    def weights(self,stream):
        stream=tuple(stream)
        if not stream or not set(stream)<=set(self.alphabet):raise ValueError('Supported unchanged alphabet required')
        result=[]
        for j in range(len(stream)):
            prefix=0.;state=(START,START);row=[];b=None if not j else stream[j-1]==self.y
            for i in range(j+1,len(stream)+1):
                u=stream[i-1];prefix+=self.first[u] if i==j+1 else self.row(state)[u];state=(state[-1],u)
                value=prefix+self.row(state)['<EOS>']+self.factors[b,stream[j]==self.q]
                if not isfinite(value) or value>1e-10:raise ValueError('Invalid complete LM-only word density')
                row.append(value)
            result.append(row)
        return result
    def snapshot(self):
        return dict(first_q_LM=str(self.lm_mass),first_q_MIX=str(self.mix_mass),target_q={str(b):str(p) for b,p in self.targets.items()},
            original_prior_counts_exact=True,empirical_spelling_removed=True,q_event_masses_matched=True)
