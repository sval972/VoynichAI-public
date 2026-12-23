"""Exact observed spelling pairs and bounded word-only diagnostics."""
from collections import Counter,defaultdict
from fractions import Fraction as F

def pair_counts(rows):
    table=defaultdict(Counter)
    for r in rows:
        if not isinstance(r.get('facs'),str) or not r['facs'] or not isinstance(r.get('dipl'),str) or not r['dipl']:raise ValueError('nonempty exact raw/canonical words required')
        table[r['facs']][r['dipl']]+=1
    return dict(table)

def lookup(table,raw):
    row=table.get(raw,{})
    if not row:return dict(supported=False,mode=None,empirical_choice_probability=None,training_occurrences=0,training_alternatives=[])
    total=sum(row.values());mode=min(row,key=lambda w:(-row[w],w))
    return dict(supported=True,mode=mode,empirical_choice_probability=F(row[mode],total),training_occurrences=total,training_alternatives=[dict(canonical=w,count=n) for w,n in sorted(row.items())])

def oracle_bound(table):
    n=sum(sum(row.values()) for row in table.values())
    if not n:raise ValueError('positive corpus required')
    if any(not row or any(not isinstance(v,int) or v<=0 for v in row.values()) for row in table.values()):raise ValueError('positive integer observations required')
    correct=sum(max(row.values()) for row in table.values());ambiguous=[row for row in table.values() if len(row)>1]
    return dict(occurrences=n,raw_types=len(table),ambiguous_raw_types=len(ambiguous),ambiguous_occurrences=sum(sum(row.values()) for row in ambiguous),majority_oracle_correct=correct,minimum_errors=n-correct,word_only_oracle_bound=F(correct,n),uses_true_labels_not_decoder=True)

def diagnosis(analysis,trueword,table,raw,vector,channel,prior):
    mode=analysis['mode'];seen=table.get(raw,{});positive=analysis['truth']['positive_candidate'];wrong=not analysis['truth']['exact_mode'];category='CORRECT' if not wrong else 'SUPPORT_ZERO' if not analysis['supported'] else 'TRUE_OUTSIDE_CANDIDATES' if not positive else 'COMPETING_TEXT_MODE';choices={r['canonical']:r for r in vector};ratios=None
    if mode in choices and trueword in choices:
        a=choices[mode];b=choices[trueword];q=F(*a['channel_probabilities'][channel])/F(*b['channel_probabilities'][channel]);p=F(*a['source_priors'][prior])/F(*b['source_priors'][prior]);ratios=dict(mode_to_true_channel=q,mode_to_true_source_prior=p,mode_to_true_joint=q*p)
    return dict(category=category,true_pair_training_count=seen.get(trueword,0),mode_pair_training_count=seen.get(mode,0),training_raw_alternatives=len(seen),wrong_supported_seen_true_unseen_mode=wrong and analysis['supported'] and seen.get(trueword,0)>0 and seen.get(mode,0)==0,ratios=ratios)
