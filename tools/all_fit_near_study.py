"""All frozen fits, one protected calibration endpoint; no source I/O."""
from collections import Counter
from math import comb,fsum
import numpy as np
from tools import profile_cell_study as cells
from tools import prefix_near_study as prefix
from tools.all_fit_near_scope import VIEWS,TAG

MODELS=prefix.MODELS;METRICS=prefix.METRICS;MARGINS=prefix.MARGINS

def state_snapshot(fits):
    def prior(p):
        result={}
        for k in ('p','first_rows','triple_a','triple_b','triple_c','triple_counts','triple_totals'):
            x=getattr(p,k,None);result[k]=x.tolist() if hasattr(x,'tolist') else x
        result['alphabet']=list(p.alphabet)
        return result
    return {v:{str(f):dict(prior=prior(x['prior']),profiles=[prior(p) for p in x['profiles']],stock=sorted(x['stock']),
        mixture_prior=list(x['mixture_prior']),vocabulary_offset=x['vocabulary_offset'],return_offsets=list(x['return_offsets']),
        substitution_weights=list(x['substitution_weights'])) for f,x in fs.items()} for v,fs in fits.items()}

def seal_models(frame_archive,packet,split,folds,grant,audit,owned,budget):
    assert frame_archive['source_role']=='DERIVED_TRAIN_PROFILE_POLICY_CAPACITY' and frame_archive['protected_access'] is False
    assert frame_archive['raw_frames_preserved'] is True and frame_archive['new_generation'] is False
    assert frame_archive['forecasts_inherited_from_qualified_source'] and not frame_archive['original_component_forecasts_recomputed']
    frames0={v:x['frames'] for v,x in frame_archive['views'].items()}
    frames,fits=cells.rebuild(prefix.parent(frames0),packet,split,folds,owned,audit,budget)
    for v,rows in frames.items():
        assert not {r['group'] for r in rows}&set(grant['groups'])
        assert set(fits[v])==set(range(5))
        for fit in fits[v].values():
            for p in [fit['prior']]+fit['profiles']:p.p.flags.writeable=False
    seal=dict(role='FROZEN_TRAIN_ALL_FIT_NEAR_MODEL_DEFINITION',original_model_packet=packet,
        training_frames=frames,
        frame_digests={v:prefix.old.base.digest(rs) for v,rs in frames.items()},fits_per_view=5,new_fit_parameters=0,new_rates=0,
        global_parameters_sealed_before_protected_read=True,protected_data_in_model_definitions=False)
    return fits,seal,state_snapshot(fits)

def assess(panels,grant,audit=False):
    assessments={}
    for v in VIEWS:
        for fold in range(5):
            key=v+'/fit'+str(fold);book=panels[key];assert set(book)==set(grant['groups'])
            support=dict(groups=len(book),records=sum(r['records'] for r in book.values()),observed_near_pairs=sum(r['observed'][0] for r in book.values()),
                same_width_groups=sum(r['same_width_pairs']>0 for r in book.values()))
            support['passes']=support['groups']>=12 and support['records']>=200 and support['observed_near_pairs']>=50 and support['same_width_groups']>=12
            tests={}
            for mi,m in enumerate(MODELS):
                tests[m]={}
                for ki,metric in enumerate(METRICS):
                    values={g:(r['observed'][ki]-r['expected'][mi][ki])/r['denominators'][ki] if r['denominators'][ki] else 0. for g,r in book.items()}
                    seed=2239000 if mi==0 and ki==0 else 2239100+10*ki+mi
                    tests[m][metric]=prefix.old.base.estimate(values,seed,MARGINS[ki],audit) if support['passes'] else dict(status='UNASSESSABLE')
            t=tests['WORD_RESET']['NEAR']
            assessments[key]=dict(support=support,tests=tests,stronger_lower_beyond_margin=t['status']=='POSITIVE' and t['range'][0]>.002+1e-9)
    return assessments

def verdict(assessments):
    if len(assessments)!=10 or not all(x['support']['passes'] for x in assessments.values()):return 'REUSED_UNASSESSABLE_ALL_FIT_NEAR_SUPPORT'
    statuses=[x['tests']['WORD_RESET']['NEAR']['status'] for x in assessments.values()]
    for status,answer in (('POSITIVE','REUSED_ALL_FIT_NEAR_SHORTFALL_TRANSPORTED'),('NEGATIVE','REUSED_ALL_FIT_NEAR_OVERPREDICTION'),
        ('EQUIVALENT','REUSED_ALL_FIT_NEAR_WITHIN_MARGIN')):
        if all(x==status for x in statuses):return answer
    return 'REUSED_OPEN_OR_MIXED_ALL_FIT_NEAR_CALIBRATION'

def project_queries(records_by_view,fits,grant,audit,budget,checkpoint):
    panels={};identity={};coverage={}
    for v in VIEWS:
        records=records_by_view[v]
        assert {r['group'] for r in records}==set(grant['groups']) and all(r['page'] in grant['pages'] for r in records)
        coverage[v]=dict(records=len(records),words=sum(len(r['text'].split(' ')) for r in records),groups=sorted({r['group'] for r in records}))
        identity[v]=prefix.old.base.digest([[r['locus'],r['group'],r['page'],r['source_index']] for r in records])
        for fold in range(5):
            key=v+'/fit'+str(fold);book={}
            for g in grant['groups']:
                selected=[r for r in records if r['group']==g]
                words,denominators,queries=prefix.forecast(selected,fits[v][fold],audit,budget)
                observed=[sum(w['observed'][ki] for w in words) for ki in range(4)]
                expected=[[fsum(w['expected'][mi][ki] for w in words) for ki in range(4)] for mi in range(4)]
                same=sum(sum(comb(n,2) for n in Counter(map(len,r['text'].split(' '))).values()) for r in selected)
                book[g]=dict(records=len(selected),words=len(words),observed=observed,expected=expected,denominators=denominators,same_width_pairs=same)
                # No target text, candidates, scores, stock flags or word ledger is emitted.
                checkpoint(dict(stage='REUSED_GROUP_COMPLETE',view=v,fit=fold,group=g,words=len(words),role=TAG));budget()
            panels[key]=book
    assessment=assess(panels,grant,audit)
    return dict(role=TAG,independent_confirmation=False,group_roster=grant['groups'],panels=panels,assessment=assessment,
        outcome=verdict(assessment),query_coverage=coverage,query_identity_sha256=identity,global_model_parameters_changed=0,
        new_fit_parameters=0,new_generations=0,original_MS_first_words_omitted=True,all_retained_words_update_causal_state=True,
        query_spellings_in_output=False,all_ten_stronger_lower_beyond_margin=all(x['stronger_lower_beyond_margin'] for x in assessment.values()))
