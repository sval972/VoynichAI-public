"""Proper lexical/EOS source after marginalizing an uncertain observed neighbor."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource

def contiguous_pairs(runs,record_index,fitting_indices):
    allowed=set(fitting_indices);pairs=[]
    for run in runs:
        ids=run['record_ids']
        for left,right in zip(ids,ids[1:]):
            a=record_index[left];b=record_index[right]
            if a in allowed and b in allowed:pairs.append((a,b,run['run_id']))
    return pairs

def predecessors(runs,record_index):
    out={};seen=set()
    for run in runs:
        for rid in run['record_ids']:
            if rid in seen:raise ValueError('word occurs in multiple sealed runs')
            seen.add(rid)
        for a,b in zip(run['record_ids'],run['record_ids'][1:]):out[record_index[b]]=dict(source_index=record_index[a],run_id=run['run_id'])
    return out

class ObservedNeighborSource:
    def __init__(self,word_counts,pair_counts):
        self.source=UnicodeEOSWordSource(word_counts);self.word_counts=dict(word_counts);den=F(sum(word_counts.values()))+F(len(word_counts),2);self.lexical={w:(n+F(1,2))/den for w,n in word_counts.items()};self.rows=defaultdict(Counter)
        for (a,b),n in pair_counts.items():
            if a not in word_counts or b not in word_counts or not isinstance(n,int) or n<=0:raise ValueError('observed positive pair counts within training vocabulary required')
            self.rows[a][b]+=n
        self.totals={a:sum(row.values()) for a,row in self.rows.items()}

    def weights(self,previous_posterior):
        if not previous_posterior or any(not isinstance(p,(int,F)) or p<0 for p in previous_posterior.values()) or sum(previous_posterior.values(),F())!=1:raise ValueError('exact normalized previous-word posterior required')
        s=F(1);t=defaultdict(F);used=[]
        for a,alpha in sorted(previous_posterior.items()):
            if not alpha or a not in self.rows:continue
            n=self.totals[a];weight=F(alpha,n+1);s-=weight*n
            for b,count in self.rows[a].items():t[b]+=weight*count
            used.append(dict(previous_word=a,posterior=alpha,following_training_occurrences=n))
        assert 0<=s<=1 and sum(t.values(),F())+s==1
        return dict(backoff_coefficient=s,observed_counts_component=dict(sorted(t.items())),previous_contexts_used=used)

    def probability(self,word,weights):
        return F(9,10)*(weights['observed_counts_component'].get(word,F())+weights['backoff_coefficient']*self.lexical.get(word,F()))+self.source.probability(word)/10

    @staticmethod
    def global_weights():return dict(backoff_coefficient=F(1),observed_counts_component={},previous_contexts_used=[])

    def model_counts(self):
        return dict(concentration=1,lexical_mixture=[9,10],pair_rows=[dict(previous_word=a,total=self.totals[a],following=[dict(word=b,count=n) for b,n in sorted(row.items())]) for a,row in sorted(self.rows.items())])
