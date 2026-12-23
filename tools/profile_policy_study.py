"""Maximal preword near forecast from inherited qualified component values."""
from collections import Counter
from fractions import Fraction
from math import fsum,isfinite
from tools import E2211 as stats

EPS=1e-8;MARGIN=.002;GUARD=1e-9
VIEWS=('ZL_EVA','IT_EVA')

def ceiling(values,donors,audit=False):
    assert len(values)==3 and isinstance(donors,int) and donors>=0
    assert all(isfinite(x) and 0<=x<=donors+EPS*max(donors,1) for x in values)
    if not donors:assert all(x==0 for x in values)
    raw=max(values)
    if audit:
        guarded=float(min(Fraction(donors),max(map(Fraction.from_float,values))+Fraction.from_float(EPS)*donors))
    else:guarded=min(float(donors),raw+EPS*donors)
    return raw,guarded

def shape_check(archive,split,folds,owned):
    assert archive['source_role']=='DERIVED_TRAIN_OBSERVED_PREFIX_NEAR' and archive['protected_access'] is False
    assert archive['original_parameters_changed'] is False and archive['raw_frames_preserved'] is True
    assert archive['new_generation'] is False and archive['actual_target_characters_used_in_expectation'] is False
    assert archive['all_histories_actual_observed_prefix'] is True and archive['original_MS_first_words_omitted'] is True
    # BOTH views' roles and exact identities before forecast/counter feature access.
    for vi,v in enumerate(VIEWS):
        frames=archive['views'][v]['frames'];assert len(frames)==(682,1575)[vi]
        assert len({r['locus'] for r in frames})==len(frames)
        assert len({r['group'] for r in frames})==(43,45)[vi]
        for r in frames:
            assert r['group'].startswith('OWN') is owned and split[r['group']]['split']=='train'
            assert r['page'] in split[r['group']]['pages'] and r['fold']==folds[r['group']]
            assert len(r['source_word_indices'])>0 and min(r['source_word_indices'])>=1
        assert sum(len(r['source_word_indices']) for r in frames)==(5000,12676)[vi]
        assert set(archive['views'][v]['book'])=={r['group'] for r in frames}

def project_group(row,frames,audit,budget):
    ledger=[];locus=None;prefix=Counter();j=0;near=0;upper=[];raws=[];old=[];donors_total=0
    expected_loci=[r['locus'] for r in frames];seen_loci=[];record_sizes={r['locus']:len(r['source_word_indices']) for r in frames}
    for w in row['words']:
        if w['locus']!=locus:
            locus=w['locus'];prefix=Counter();j=0;seen_loci.append(locus)
        assert w['position']==j and j<record_sizes[locus] and 1<=w['width']<=512
        q=prefix[w['width']];values=[float(x[0]) for x in w['component_expectations']]
        raw,guarded=ceiling(values,q,audit);y=w['observed'][0]
        assert isinstance(y,int) and 0<=y<=q
        word_expectation=float(w['expected'][0][0]);assert min(values)-EPS*max(q,1)<=word_expectation<=max(values)+EPS*max(q,1)
        ledger.append(dict(locus=locus,position=j,width=w['width'],observed=y,donors=q,components=values,raw_upper=raw,
            guarded_upper=guarded,original_WORD_RESET_expectation=word_expectation))
        near+=y;upper.append(guarded);raws.append(raw);old.append(word_expectation);donors_total+=q
        prefix[w['width']]+=1;j+=1;budget()
    assert seen_loci==expected_loci and len(ledger)==sum(record_sizes.values())
    assert donors_total==row['same_width_pairs'] and near==row['observed'][5]
    den=row['denominators'][0];assert den==row['observed'][3] and den>0
    observed=near/den;upper_rate=fsum(upper)/den;raw_rate=fsum(raws)/den;old_rate=fsum(old)/den
    gap=observed-upper_rate;oldgap=observed-old_rate;uplift=upper_rate-old_rate
    assert abs(gap-(oldgap-uplift))<1e-12
    return dict(words=ledger,records=len(frames),all_pairs=den,same_width_pairs=donors_total,observed_near_pairs=near,
        observed_rate=observed,raw_upper_rate=raw_rate,guarded_upper_rate=upper_rate,gap=gap,original_WORD_RESET_gap=oldgap,
        envelope_uplift=uplift,numerical_guard_rate=upper_rate-raw_rate)

def assess(book,vi,audit=False):
    support=dict(groups=len(book),records=sum(x['records'] for x in book.values()),observed_near_pairs=sum(x['observed_near_pairs'] for x in book.values()),
        same_width_groups=sum(x['same_width_pairs']>0 for x in book.values()))
    support['passes']=support['groups']>=20 and support['records']>=200 and support['observed_near_pairs']>=50 and support['same_width_groups']>=20
    companion=dict(original_WORD_RESET_mean_gap=fsum(x['original_WORD_RESET_gap'] for x in book.values())/len(book),
        mean_envelope_uplift=fsum(x['envelope_uplift'] for x in book.values())/len(book),
        mean_numerical_guard=fsum(x['numerical_guard_rate'] for x in book.values())/len(book))
    if not support['passes']:return dict(support=support,test=dict(status='UNASSESSABLE'),robust=False,**companion)
    test=stats.estimate({g:x['gap'] for g,x in book.items()},2238100+100000*vi,MARGIN,audit)
    robust=test['status']=='POSITIVE' and test['range'][0]>MARGIN+GUARD
    return dict(support=support,test=test,robust=robust,lower_endpoint_must_exceed_margin=True,**companion)

def verdict(views):
    if len(views)!=2 or not all(x['assessment']['support']['passes'] for x in views.values()):return 'UNASSESSABLE_PROFILE_POLICY_CAPACITY'
    panels=[x['assessment'] for x in views.values()]
    if all(x['robust'] for x in panels):return 'GROUP_ROBUST_PROFILE_POLICY_SHORTFALL'
    if all(x['test']['status']=='POSITIVE' for x in panels):return 'COHORT_PROFILE_POLICY_SHORTFALL_NOT_ROBUST'
    if all(x['test']['status']=='NEGATIVE' for x in panels):return 'UPPER_CAPACITY_NOT_OBSTRUCTED_AT_MARGIN'
    if all(x['test']['status']=='EQUIVALENT' for x in panels):return 'UPPER_GAP_WITHIN_PRACTICAL_BAND'
    return 'OPEN_OR_MIXED_PROFILE_POLICY_CAPACITY'

def evaluate(archive,split,folds,audit,owned,budget,checkpoint):
    shape_check(archive,split,folds,owned);views={}
    for vi,v in enumerate(VIEWS):
        source=archive['views'][v];book={}
        for g,row in source['book'].items():
            frames=[r for r in source['frames'] if r['group']==g]
            book[g]=project_group(row,frames,audit,budget)
            checkpoint(dict(stage='GROUP_COMPLETE',view=v,group=g,words=len(book[g]['words'])))
        result=assess(book,vi,audit)
        assert abs(result['original_WORD_RESET_mean_gap']-source['assessment']['tests']['WORD_RESET']['NEAR']['mean'])<1e-10
        views[v]=dict(frames=source['frames'],book=book,assessment=result)
    return dict(source_role='DERIVED_TRAIN_PROFILE_POLICY_CAPACITY',protected_access=False,raw_frames_preserved=True,
        original_MS_first_words_omitted=True,original_component_forecasts_recomputed=False,forecasts_inherited_from_qualified_source=True,
        all_histories_actual_observed_prefix=True,actual_target_characters_used_in_expectation=False,
        new_generation=False,probability_certificate=False,numerical_accuracy_assumption_per_donor=EPS,
        views=views,outcome=verdict(views))
