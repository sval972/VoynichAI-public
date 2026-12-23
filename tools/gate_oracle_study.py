"""Unchanged common-fit laws with an explicit two-bit target-category oracle."""
from collections import Counter
from math import comb,fsum,exp
import numpy as np
from src.statistics.productive_profile_state import ProfileSchedules
from tools import gate_oracle_core as core
from tools import common_near_study as common
from tools.all_fit_near_study import state_snapshot
VIEWS=common.VIEWS;MODELS=core.qualified.MODELS;METRICS=core.qualified.METRICS[:3]

def forecast(records,fit,audit,budget):
    page=None;previous=[];ledger=[];denominators=[0,0,0,0];maximum_norm=maximum_identity=0.;queries=0
    for r in records:
        if r['page']!=page:
            rows,memory=core.qualified.old.histories(fit,audit,True);states=ProfileSchedules(fit['mixture_prior'],audit);page=r['page'];previous=[]
        for row in rows:row.reset_context()
        states.begin_record();words=r['text'].split(' ');prefix=[]
        denominators[0]+=comb(len(words),2);denominators[1]+=comb(len(words),2);denominators[2]+=len(words)*len(previous);denominators[3]+=len(words)
        for j,word in enumerate(words):
            width=len(word);laws=[core.qualified.old.reused.make_baseline(row,memory,fit,width,audit) for row in rows]
            donors=Counter(w for w in prefix if len(w)==width);adjacent=Counter(w for w in previous if len(w)==width)
            states.states['WORD_RESET'].reset()
            weights=[core.qualified.cells.state_log_weights(states.states[m],audit) for m in MODELS[:3]]+[[0.]]
            comp,nums,classes,pools,count=core.component_table(laws,donors,adjacent,width,tuple(fit['prior'].alphabet[:-1]),audit)
            ordinary,conditional,masses,logmasses,positive,norm,identity=core.condition_table(comp,nums,classes,weights)
            maximum_norm=max(maximum_norm,norm);maximum_identity=max(maximum_identity,identity);queries+=count
            assert max(conditional[:,:,0].ravel(),default=0)<=sum(donors.values())+1e-8
            assert max(conditional[:,:,1].ravel(),default=0)<=sum(donors.values())+1e-8
            assert max(conditional[:,:,2].ravel(),default=0)<=sum(adjacent.values())+1e-8
            # Only now select the actual TWO COARSE BITS; expectation interfaces
            # above never accepted current target spelling or category.
            unknown=int(word not in fit['stock']);category=2*unknown+int(word in pools[unknown])
            oracle,actual_logmass=core.select_category(conditional,logmasses,positive,category)
            observed=[sum(len(d)==width and sum(a!=b for a,b in zip(d,word))==1 for d in prefix),sum(d==word for d in prefix),sum(d==word for d in previous),unknown]
            assert all(oracle[:,3]==unknown)
            ledger.append([r['locus'],j,width,category,observed,ordinary.tolist(),oracle.tolist(),actual_logmass.tolist()])
            logs=[float(law.log_probability(word)) for law in laws];states.observe(logs[:2])
            for row in rows:row.observe_word(word)
            memory.observe(word,j+1<len(words));prefix.append(word);budget()
        previous=words
    return ledger,denominators,dict(maximum_category_normalization_error=maximum_norm,maximum_total_expectation_identity_error=maximum_identity),queries

def assess(panels,audit=False):
    out={}
    for key,book in panels.items():
        support=dict(groups=len(book),records=sum(r['records'] for r in book.values()),observed_near_pairs=sum(r['observed'][0] for r in book.values()),same_width_groups=sum(r['same_width_pairs']>0 for r in book.values()))
        support['passes']=support['groups']>=20 and support['records']>=200 and support['observed_near_pairs']>=50 and support['same_width_groups']>=20
        tests={}
        for mi,m in enumerate(MODELS):
            tests[m]={}
            for ki,metric in enumerate(METRICS):
                values={g:(r['observed'][ki]-r['oracle_expected'][mi][ki])/r['denominators'][ki] if r['denominators'][ki] else 0. for g,r in book.items()}
                seed=2240100 if mi==0 and ki==0 else 2240200+10*ki+mi
                tests[m][metric]=core.qualified.old.base.estimate(values,seed,.002,audit) if support['passes'] else dict(status='UNASSESSABLE')
        t=tests['WORD_RESET']['NEAR'];out[key]=dict(support=support,tests=tests,stronger_lower_beyond_margin=t['status']=='POSITIVE' and t['range'][0]>.002+1e-9)
    return out

def verdict(assessment):
    if len(assessment)!=4 or not all(x['support']['passes'] for x in assessment.values()):return 'UNASSESSABLE_ORACLE_CATEGORY_NEAR'
    statuses=[x['tests']['WORD_RESET']['NEAR']['status'] for x in assessment.values()]
    for status,result in [('POSITIVE','ORACLE_CATEGORY_NEAR_SHORTFALL'),('NEGATIVE','ORACLE_CATEGORY_NEAR_OVERPREDICTION'),('EQUIVALENT','ORACLE_CATEGORY_NEAR_WITHIN_MARGIN')]:
        if all(x==status for x in statuses):return result
    return 'OPEN_OR_MIXED_ORACLE_CATEGORY_NEAR'

def validate_geometry(frames,matched,owned):
    assert sum(len(rs) for rs in frames.values())==2257 and sum(len(r['text'].split(' ')) for rs in frames.values() for r in rs)==17676
    assert all(r['group'].startswith('OWN') is owned for rs in frames.values() for r in rs)
    if not owned:assert [len(matched[v]) for v in VIEWS]==[679,679] and [sum(len(r['text'].split(' ')) for r in matched[v]) for v in VIEWS]==[4968,5023]

def evaluate(archive,packet,split,folds,owned,audit,budget,checkpoint,seal):
    assert archive['source_role']=='DERIVED_TRAIN_COMMON_CROSSED_PREFIX_NEAR' and archive['protected_access'] is False
    assert archive['global_parameters_unchanged_after_query'] and archive['raw_frames_preserved'] and archive['new_generations']==0
    assert packet['role']=='FROZEN_COMMON_TRAIN_MODEL_DEFINITION' and not packet['protected_data_in_model_definitions'] and packet['globals_sealed_before_any_query_forecast']
    frames=archive['original_frames'];matched,disposition=common.match_locations(frames,split,folds,audit)
    assert frames==packet['original_full_TRAIN_frames'] and disposition==archive['matching_disposition']==packet['matching_disposition']
    assert packet['definitions']==archive['fit_definitions'] and packet['common_labels']==archive['common_labels'] and packet['source_labels']==archive['source_labels']
    assert {v:core.qualified.old.base.digest(rs) for v,rs in matched.items()}==archive['matched_record_digests']
    validate_geometry(frames,matched,owned)
    assert set(packet['models'])==set(VIEWS)
    for v in VIEWS:
        for f in range(5):
            definition=packet['definitions'][v][str(f)]
            for name,foldset in [('fitting_groups',set(range(5))-{f,(f+1)%5}),('reserve_groups',{(f+1)%5}),('query_groups',{f})]:
                assert definition[name]==sorted({r['group'] for r in matched[v] if r['fold'] in foldset})
    fits={v:{int(f):core.restore_fit(d,audit) for f,d in ds.items()} for v,ds in packet['models'].items()}
    assert all(set(fs)==set(range(5)) for fs in fits.values()) and state_snapshot(fits)==packet['models']
    before=core.qualified.old.base.digest(state_snapshot(fits));seal(packet)
    panels={};maximum=0.;norm=identity=0.
    for fitview in VIEWS:
        for obsview in VIEWS:
            key=fitview+'__'+obsview;book={}
            for g in sorted({r['group'] for r in matched[obsview]}):
                records=[r for r in matched[obsview] if r['group']==g];fit=fits[fitview][folds[g]]
                words,denoms,errors,calls=forecast(records,fit,audit,budget);old=archive['panels'][key][g]
                actual=[sum(w[4][k] for w in words) for k in range(4)]
                ordinary=[[fsum(w[5][mi][k] for w in words) for k in range(4)] for mi in range(4)]
                oracle=[[fsum(w[6][mi][k] for w in words) for k in range(4)] for mi in range(4)]
                assert actual==old['observed'] and denoms==old['denominators'] and len(words)==old['words'] and len(records)==old['records']
                maximum=max(maximum,float(np.max(abs(np.array(ordinary)-np.array(old['expected'])))));assert maximum<1e-8
                counts=[sum(w[3]==c for w in words) for c in range(4)]
                book[g]=dict(records=len(records),words=len(words),observed=actual,denominators=denoms,same_width_pairs=old['same_width_pairs'],ordinary_expected=ordinary,source_ordinary_expected=old['expected'],oracle_expected=oracle,category_counts=counts,word_ledger=words)
                norm=max(norm,errors['maximum_category_normalization_error']);identity=max(identity,errors['maximum_total_expectation_identity_error'])
                checkpoint(dict(stage='ORACLE_QUERY_GROUP_COMPLETE',cell=key,group=g,words=len(words),density_calls=calls));budget()
            panels[key]=book
    assert core.qualified.old.base.digest(state_snapshot(fits))==before
    assessment=assess(panels,audit)
    return dict(source_role='DERIVED_TRAIN_GATE_ORACLE_NEAR',protected_access=False,raw_frames_preserved=True,original_frames=frames,matching_disposition=disposition,matched_record_digests=archive['matched_record_digests'],common_groups=archive['common_groups'],fit_definition_digest=core.qualified.old.base.digest(packet['definitions']),panels=panels,assessment=assessment,outcome=verdict(assessment),all_four_stronger_lower_beyond_margin=all(x['stronger_lower_beyond_margin'] for x in assessment.values()),original_MS_first_words_omitted=True,extra_target_information=['FITTING_VOCABULARY_UNFAMILIAR','QUALIFIED_512_ADDRESS_RETURN'],target_spelling_or_edges_given=False,all_categories_prepared_before_actual_category_selection=True,global_parameters_unchanged_after_query=True,global_model_parameters_changed=0,new_generations=0,ordinary_source_maximum_delta=maximum,maximum_category_normalization_error=norm,maximum_total_expectation_identity_error=identity,word_ledger_schema=['locus','retained_position','width','actual_category_2U_plus_R','observed_4moments','ordinary_4models_4moments','oracle_4models_4moments','actual_category_logmass_4models'],unfamiliar_target_bit_supplied_not_predictively_assessed=True)
