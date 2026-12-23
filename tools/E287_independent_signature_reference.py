"""Full per-position transition eligibility and exact-prior exclusion reference.

No producer signature, bound or probability kernel supplies expected values.
"""
from fractions import Fraction as F
from collections import defaultdict
from functools import lru_cache
import sys

class TransitionTables:
    def __init__(self,rules,bound=8):
        self.rules=tuple(rules);self.bound=bound
    @lru_cache(maxsize=None)
    def available(self,word):
        return tuple(tuple(index for index,(spelling,unit) in enumerate(self.rules)
                           if word[pos:pos+len(spelling)]==spelling)
                     for pos in range(len(word)))
    def table(self,raw,word):
        availability=self.available(word)
        # Rule-output matches and wildcard transitions depend only on this raw
        # and the declared rule/unit inventories, so those constant columns
        # need not be duplicated for every candidate.
        return tuple((min(self.bound,len(word)-i),availability[i],
                      tuple(word[i:i+1]==raw[j:j+1] for j in range(len(raw))))
                     for i in range(len(word)))

def classes(raw,words,table):
    groups=defaultdict(list)
    for word in words:groups[table.table(raw,word)].append(word)
    lookup={word:members for members in groups.values() for word in members}
    return groups,lookup

def reference_exclusion(truth,words,prior,lookup):
    if truth not in lookup:return dict(excluded=True,reason='TRUTH_OUTSIDE_SUPPORT',competitor=None,prior_ratio=None,candidate_count=len(words),class_size=0,dominance_gap_lower_bound=None)
    members=lookup[truth];ranked=sorted(members,key=lambda word:(-prior[word],word));winner=ranked[0];ratio=prior[winner]/prior[truth]
    # Extra one-machine-epsilon allowance makes this rational proof stricter
    # than the producer's converted-ratio bound. Classification must agree.
    floor=(1-F(1,10**10))/len(words)-F(1,10**12)
    lower=(ratio*(1-17*F(sys.float_info.epsilon))-1)*floor
    if ratio==1 and winner<truth:reason='EQUAL_PRIOR_EARLIER_SPELLING';excluded=True
    elif ratio>1 and floor>0 and lower>F(1,10**12)+F(1,10**14):reason='STRICT_PRIOR_DOMINANCE';excluded=True
    else:reason='NOT_EXCLUDED_BY_SIGNATURE';excluded=False
    return dict(excluded=excluded,reason=reason,competitor=winner if excluded else None,prior_ratio=ratio if excluded else None,candidate_count=len(words),class_size=len(members),dominance_gap_lower_bound=lower if ratio>1 else None)
