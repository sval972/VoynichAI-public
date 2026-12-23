"""Firstword-integrated arrival law plus immutable E1177space polynomial."""
import math
from src.statistics.hidden_spaces import Projector as CompleteProjector,bootstrap,MODELS
from src.statistics.productive_q_words import START

class ArrivalLaw:
    def __init__(self,law,kernel):
        self.law=law;self.glyphs=tuple(law.glyphs);r=kernel['arrival_mass'];end=kernel['first_word_end_probability']
        if tuple(kernel['glyphs'])!=self.glyphs or len(r)!=len(self.glyphs) or not 0<end<1 or any(not math.isfinite(x) or x<=0 for x in r) or abs(math.fsum(r)+end-1)>1e-10:raise ValueError('Original unnormalized first-word arrival required')
        self.first=dict(zip(self.glyphs,r));self.mass=math.fsum(r)
    def row(self,h):return self.law.row((' ',h[1]) if h[0]==START else h)

class Projector:
    def __init__(self,law,kernel):self.arrival=ArrivalLaw(law,kernel);self.dp=CompleteProjector(self.arrival);self.kernel=kernel
    def score(self,G,K,count_log):
        if type(K)is not int or not 2<=K<=64 or abs(count_log-self.kernel['word_count_log_probabilities'][K])>1e-12:raise ValueError('Original K/P(K), not visible count')
        r=self.dp.score(G,K-1,count_log)
        return dict(**r,original_K=K,visible_words=K-1,arrival_mass_sum=self.arrival.mass,arrival_mass_for_first_observed_glyph=self.arrival.first[G[0]],whole_firstword_integrated=True)

def decision(summaries):
    assert len(summaries)==2
    if all(s['mean']>.005 and s['low']>0 for s in summaries):return 'CONTEXT_ADVANTAGE_WITH_TAIL_SPACES_HIDDEN'
    if all(s['mean']<-.005 and s['high']<0 for s in summaries):return 'EMISSION_ADVANTAGE_WITH_TAIL_SPACES_HIDDEN'
    return 'UNRESOLVED_WITH_TAIL_SPACES_HIDDEN'
