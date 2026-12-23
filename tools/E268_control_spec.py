from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
import random
from src.statistics.conditional_abbreviation_channel import ConditionalAbbreviationChannel

PRIORS=('FREQUENCY','UNIFORM')
SENTINEL='\U0010fffd'

def restore_channel(record):
    m=record['model'];assert m['variant']=='FULL_POSITION'
    channel=ConditionalAbbreviationChannel('FULL_POSITION',F(*m['alpha']))
    channel.pooled=Counter({tuple(r['event']):r['count'] for r in m['pooled']})
    channel.contexts={c:Counter({tuple(r['event']):r['count'] for r in rows}) for c,rows in m['contexts'].items()}
    channel.markers=tuple(tuple(e) for e in m['markers']);channel.by_initial=defaultdict(list)
    for e in channel.markers:channel.by_initial[e[1][0]].append(e)
    assert channel.model_counts()==m
    return channel

def select_targets(source,decisions):
    selected=[]
    for held in range(5):
        eligible=[i for i,d in enumerate(decisions) if d['eligible'] and d['fold']==held and bool(source[i]['spans'])]
        order=sorted(eligible,key=lambda i:(sha256(('E268-held-pilot-v1\0'+source[i]['record_id']).encode('utf-8')).hexdigest(),i))
        assert len(order)>=20
        for index in order[:20]:selected.append(dict(source_index=index,fold=held,selection_sha256=sha256(('E268-held-pilot-v1\0'+source[index]['record_id']).encode('utf-8')).hexdigest(),original_reference=source[index]))
    return selected

def observations(target):
    raw=target['original_reference']['facs'];rid=target['original_reference']['record_id']
    seed=sha256(('E268-order-perturb-v1\0'+rid).encode('utf-8')).hexdigest();indices=list(range(len(raw)));random.Random(int(seed,16)).shuffle(indices)
    altered=''.join(raw[i] for i in indices)
    return [dict(kind='ORIGINAL',surface=raw),dict(kind='ORDER_PERTURBED',surface=altered,original_indices=indices,seed_sha256=seed,identical_to_original=altered==raw),dict(kind='SENTINEL',surface=raw+SENTINEL)]

def encode(value):
    if isinstance(value,F):return [value.numerator,value.denominator]
    if isinstance(value,dict):return {str(k):encode(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [encode(v) for v in value]
    return value

def summary(records):
    out={}
    for prior in PRIORS:
        original=[r for r in records if r['prior']==prior and r['kind']=='ORIGINAL'];perturbed=[r for r in records if r['prior']==prior and r['kind']=='ORDER_PERTURBED'];sentinel=[r for r in records if r['prior']==prior and r['kind']=='SENTINEL']
        out[prior]=dict(original_cases=len(original),original_exact=sum(r['truth']['exact_mode'] for r in original),original_supported=sum(r['analysis']['supported'] for r in original),truth_absent_vocabulary=sum(not r['truth']['in_training_vocabulary'] for r in original),truth_not_positive_candidate=sum(not r['truth']['positive_candidate'] for r in original),original_wrong_with_posterior_ge_99pct=sum(not r['truth']['exact_mode'] and r['analysis']['max_word_posterior'] is not None and F(*r['analysis']['max_word_posterior'])>=F(99,100) for r in original),original_true_posterior_mean=sum((F(*r['truth']['posterior']) for r in original),F())/len(original),perturbed_supported=sum(r['analysis']['supported'] for r in perturbed),perturbed_posterior_ge_99pct=sum(r['analysis']['max_word_posterior'] is not None and F(*r['analysis']['max_word_posterior'])>=F(99,100) for r in perturbed),perturbed_identical_cases=sum(r['identical_to_original'] for r in perturbed),perturbed_changed_supported=sum(r['analysis']['supported'] and not r['identical_to_original'] for r in perturbed),perturbed_changed_posterior_ge_99pct=sum(not r['identical_to_original'] and r['analysis']['max_word_posterior'] is not None and F(*r['analysis']['max_word_posterior'])>=F(99,100) for r in perturbed),sentinel_supported=sum(r['analysis']['supported'] for r in sentinel))
    predictions=dict(frequency_original_exact_at_least_80=out['FREQUENCY']['original_exact']>=80,frequency_exact_strictly_exceeds_uniform=out['FREQUENCY']['original_exact']>out['UNIFORM']['original_exact'],both_priors_refuse_all_sentinels=all(r['sentinel_supported']==0 for r in out.values()))
    return encode(dict(prior_metrics=out,predictions=predictions,joint_descriptive_pass=all(predictions.values()),inverse_records=len(records),conditional_known_learned_channel_and_closed_source_vocabulary=True,no_target_text_or_length_input=True,no_native_or_confidence_calibration_claim=True))
