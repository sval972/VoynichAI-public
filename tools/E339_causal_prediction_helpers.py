from fractions import Fraction as F
from collections import Counter
import math
from tools.E339_natural_causal_spec import *
from src.statistics.causal_token_edit_probability import CausalTokenEditModel,EndingContextModel
from src.statistics.causal_token_context_pool import CausalContextPoolPredictor

def fitted(pairs):
 edit=CausalTokenEditModel(ALPHABET,ACTION_ALPHA,EMISSION_ALPHA).fit(pairs);ending=EndingContextModel(ALPHABET,ENDING_STRENGTH).fit(pairs);model=CausalContextPoolPredictor(ending,edit,(p for p,t in pairs),FITTED_EDIT_WEIGHT);base=ending.base
 snapshot=dict(fit_pairs=pairs,alignments=edit.alignments,action_counts={k:dict(sorted(v.items())) for k,v in sorted(edit.action_counts.items())},emission_counts={k:dict(sorted(v.items())) for k,v in sorted(edit.emission_counts.items())},ending_first_counts={k:dict(sorted(v.items())) for k,v in sorted(ending.first_counts.items())},source_counts2=[dict(role=r,context=c,counts=dict(sorted(v.items()))) for (r,c),v in sorted(base.counts.items())],source_counts1=[dict(role=r,previous=c,counts=dict(sorted(v.items()))) for (r,c),v in sorted(base.first_counts.items())],source_counts0=[dict(role=r,counts=dict(sorted(v.items()))) for r,v in sorted(base.unigram_counts.items())],source_character_EOS_events=base.total_training_characters,pool_word_frequencies=dict(sorted(model.frequencies.items())))
 return model,snapshot

def predict(model,records):
 out=[];sums=Counter();supported=known=novel=0
 for r in records:
  previous,target=r['previous'],r['target'];q=model.probabilities(previous,target);p={k:q[k] for k in ('ENDING','LOCAL','POOL')};p['RAW']=model.ending.base.canonical_probability(target,'OTHER');p['EDIT']=model.edit.word_probability(previous,target);assert all(v>0 for v in p.values());bits={k:math.log2(v.denominator)-math.log2(v.numerator) for k,v in p.items()};sums.update(bits);support=q['support'];supported+=support['matched'];known+=support['matched'] and support['previous_in_training_pool'];novel+=support['matched'] and not support['previous_in_training_pool'];out.append(dict(reference=r,support=support,word=p,bits=bits))
 n=len(records);assert n>0
 summary=dict(evaluation_pairs=n,supported_pairs=supported,known_supported_pairs=known,novel_supported_pairs=novel,fallback_pairs=n-supported,total_bits=dict(sums),mean_bits={k:sums[k]/n for k in ('RAW','ENDING','EDIT','LOCAL','POOL')},LOCAL_over_ENDING_bits=(sums['ENDING']-sums['LOCAL'])/n,LOCAL_over_POOL_bits=(sums['POOL']-sums['LOCAL'])/n)
 return out,summary
