"""Independent first-arrival adapter over qualified reverse space polynomial."""
import math
from tools.E1177_oracle import Projector as ReverseProjector,bootstrap
from tools.E1112_word_oracle import S

class TailRows:
    def __init__(self,original,kernel):
        self.original=original;self.glyphs=tuple(original.glyphs)
        if len(kernel['arrival_mass'])!=len(self.glyphs):raise ValueError('Arrival dimension')
        self.first={u:kernel['arrival_mass'][i] for i,u in enumerate(self.glyphs)}
        if list(self.glyphs)!=kernel['glyphs'] or len(kernel['arrival_mass'])!=len(self.glyphs) or min(self.first.values())<=0 or not 0<kernel['first_word_end_probability']<1 or abs(sum(self.first.values())+kernel['first_word_end_probability']-1)>1e-10:raise ValueError('Invalid original subprobability arrival')
    def row(self,context):
        a,b=context
        return self.original.row((' ' if a==S else a,b))

class Projector:
    def __init__(self,law,kernel):self.law=TailRows(law,kernel);self.kernel=kernel;self.reverse=ReverseProjector(self.law)
    def score(self,G,K,count_log):
        if type(K)is not int or K<2 or K>64 or abs(self.kernel['word_count_log_probabilities'][K]-count_log)>1e-12:raise ValueError('Original count normalizer required')
        result=self.reverse.score(G,K-1,count_log)
        return dict(**result,original_K=K,visible_words=K-1,arrival_mass_sum=math.fsum(self.law.first.values()),arrival_mass_for_first_observed_glyph=self.law.first[G[0]],whole_firstword_integrated=True)
