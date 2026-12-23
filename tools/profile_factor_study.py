"""Full own-history generation for the two exactly crossed fixed profile factors."""
from math import fsum,log
from random import Random
import time
import numpy as np
from tools import profile_cell_study as cells
from tools import productive_profile_study as old
from tools.internal_template_pure_helpers import opportunity_inference
from tools import pair_class_accounting as pairs
from src.statistics.profile_factor_crossover import MODES,draw_factor,factor_logs

VIEWS=old.VIEWS


def forecast(records,fit,audit,budget):
    page=None;ledger=[]
    for r in records:
        if r['page']!=page:rows,memory=old.histories(fit,audit,True);page=r['page']
        for row in rows:row.reset_context()
        words=r['text'].split(' ')
        for j,word in enumerate(words):
            laws=[old.reused.make_baseline(row,memory,fit,len(word),audit) for row in rows]
            scores=list(factor_logs(laws,fit['mixture_prior'],word,audit))+[laws[2].log_probability(word)]
            ledger.append(dict(locus=r['locus'],position=j,width=len(word),unfamiliar=word not in fit['stock'],scores=[x/log(2) for x in scores]))
            for row in rows:row.observe_word(word)
            memory.observe(word,j+1<len(words));budget()
    return ledger


def draw(supplied,fit,mode,seed,audit,budget):
    assert mode in MODES;page=None;texts=[];rng=Random(seed)
    for r in supplied:
        assert set(r)=={'page','locus','widths'}
        if r['page']!=page:rows,memory=old.histories(fit,audit,True);page=r['page']
        for row in rows:row.reset_context()
        words=[]
        for j,width in enumerate(r['widths']):
            laws=[old.reused.make_baseline(row,memory,fit,width,audit) for row in rows]
            word=draw_factor(laws,fit['mixture_prior'],mode,rng,audit);assert len(word)==width
            words.append(word)
            for row in rows:row.observe_word(word)
            memory.observe(word,j+1<len(r['widths']));budget()
        texts.append(' '.join(words))
    return texts


def assess(book,vi,audit,budget):
    near=old.base.METRICS.index('DISTINCT_PAIR')
    actual=np.mean([old.base.rates(x['observed']) for x in book.values()],axis=0)
    generation={};errors={}
    for mi,mode in enumerate(MODES):
        cohorts=np.array([np.mean([old.base.rates(r['generation'][mode][di]['moments']) for r in book.values()],axis=0) for di in range(19)])
        tests={}
        for i,(name,margin) in enumerate(zip(old.base.METRICS,old.base.MARGINS)):
            lo,hi,mean=float(cohorts[:,i].min()),float(cohorts[:,i].max()),float(cohorts[:,i].mean())
            tests[name]=dict(actual=float(actual[i]),mean=mean,range=[lo,hi],margin=margin,supplied=i==0,
                passes=bool(lo<=actual[i]<=hi and abs(mean-actual[i])<=margin))
        raw=all(tests[m]['passes'] for m in old.base.METRICS[1:])
        standardized=opportunity_inference(book,mode,2237200+100000*vi+mi,audit,budget)
        generation[mode]=dict(tests=tests,raw_joint=raw,standardized_near=standardized,
            conditional_joint=raw and standardized['status']=='EQUIVALENT')
        errors[mode]={g:abs(old.base.rates(r['observed'])[near]-fsum(old.base.rates(z['moments'])[near] for z in r['generation'][mode])/19) for g,r in book.items()}
    values={g:errors['PROFILE_CELL'][g]-errors['PROFILE_INTERIOR'][g] for g in book}
    # The standardized support census records original near instances and opportunities.
    support=generation[MODES[0]]['standardized_near']['support']
    passes=support['groups']>=20 and support['observed_near_pairs']>=50 and support['same_width_groups']>=20
    primary=old.base.estimate(values,2237100+100000*vi,.002,audit) if passes else dict(status='UNASSESSABLE')
    return dict(primary=primary,primary_support=dict(support,passes=passes),group_errors=errors,generation=generation)


def verdict(views):
    if len(views)!=2 or not all(x['assessment']['primary_support']['passes'] for x in views.values()):return 'UNASSESSABLE_PROFILE_FACTOR_GENERATION'
    statuses=[x['assessment']['primary']['status'] for x in views.values()]
    winner='PROFILE_INTERIOR' if statuses==['POSITIVE','POSITIVE'] else 'PROFILE_CELL' if statuses==['NEGATIVE','NEGATIVE'] else None
    if winner:
        joint=all(x['assessment']['generation'][winner]['conditional_joint'] for x in views.values())
        return winner+('_COMPONENT_ADVANTAGE_AND_CONDITIONAL_JOINT' if joint else '_COMPONENT_ADVANTAGE_ONLY')
    if statuses==['EQUIVALENT','EQUIVALENT']:return 'NEAR_ERROR_WITHIN_PRACTICAL_BAND'
    return 'OPEN_OR_MIXED_PROFILE_FACTOR_GENERATION'


def source_projection(data):
    return dict(source_role='DERIVED_TRAIN_PROFILE_CELL_ATTRIBUTION',protected_access=False,original_parameters_changed=False,
        raw_frames_preserved=True,original_MS_first_words_omitted=True,views={v:dict(frames=x['frames'],book={g:dict(
        words=b['original_cell_words'],original_full_words=b['original_full_words']) for g,b in x['book'].items()}) for v,x in data['views'].items()})


def evaluate(archive,packet,split,folds,audit,owned,budget,checkpoint,save_cohort,cohort_budget,replay_cohort=None):
    assert archive['source_role']=='DERIVED_TRAIN_PROFILE_CELL_ATTRIBUTION' and archive['protected_access'] is False
    assert archive['original_parameters_changed'] is False and archive['raw_frames_preserved'] is True
    frames,fits=cells.rebuild(cells.parent_from_output(archive),packet,split,folds,owned,audit,budget)
    views={};maximum=0.
    for vi,v in enumerate(VIEWS):
        book={}
        for g in sorted({r['group'] for r in frames[v]}):
            records=[r for r in frames[v] if r['group']==g];fit=fits[v][folds[g]]
            words=forecast(records,fit,audit,budget);previous=archive['views'][v]['book'][g]['words']
            assert len(words)==len(previous)
            for new,prior in zip(words,previous):
                assert (new['locus'],new['position'],new['width'],new['unfamiliar'])==(prior['locus'],prior['position'],prior['width'],prior['unfamiliar'])
                expected=[prior['scores']['INTERIOR'][0]-prior['scores']['INTERIOR'][3],prior['scores']['CELL'][0]-prior['scores']['CELL'][3]]
                maximum=max(maximum,max(abs(new['scores'][i]-new['scores'][2]-expected[i]) for i in (0,1)));assert maximum<1e-8
            observed=old.base.moments(records,[r['text'] for r in records],fit['stock'],audit)
            counted=pairs.pair_counts([r['text'] for r in records],fit['stock'],audit)
            book[g]=dict(records=len(records),words=words,original_cell_words=previous,
                original_full_words=archive['views'][v]['book'][g]['original_full_words'],observed=observed,observed_pairs=counted,
                generation={m:[] for m in MODES})
            checkpoint(dict(stage='INHERITED_FORECAST_IDENTITY',view=v,group=g))
        views[v]=dict(frames=frames[v],book=book)
    for di in range(19):
        began=time.perf_counter()
        for vi,v in enumerate(VIEWS):
            for gi,g in enumerate(sorted(views[v]['book'])):
                records=[r for r in frames[v] if r['group']==g];fit=fits[v][folds[g]];book=views[v]['book'][g]
                for mi,mode in enumerate(MODES):
                    seed=2237000+100000*vi+10000*folds[g]+100*gi+1000000*mi+di
                    if replay_cohort is None:
                        texts=draw(old.reused.schedule(records),fit,mode,seed,audit,budget)
                    else:
                        assert owned and not audit,'Partial delivery recovery is owned producer only'
                        texts=replay_cohort(v,g,mode,di,seed,records)
                    moments=old.base.moments(records,texts,fit['stock'],audit)
                    assert [moments[i] for i in (0,1,3,6)]==[book['observed'][i] for i in (0,1,3,6)]
                    counted=pairs.pair_counts(texts,fit['stock'],audit);output=save_cohort(v,g,mode,di,texts)
                    book['generation'][mode].append(dict(moments=moments,pairs=counted,sha256=old.base.digest(texts),seed=seed,output=output))
                    checkpoint(dict(stage='COHORT_GROUP_COMPLETE',view=v,group=g,model=mode,draw=di))
        if di==0:cohort_budget(time.perf_counter()-began)
        checkpoint(dict(stage='COMPLETE_BOTH_VIEW_TWO_LAW_COHORT',draw=di))
    for vi,v in enumerate(VIEWS):views[v]['assessment']=assess(views[v]['book'],vi,audit,budget)
    return dict(source_role='DERIVED_TRAIN_PROFILE_FACTOR_CROSSOVER',views=views,outcome=verdict(views),protected_access=False,
        raw_frames_preserved=True,original_MS_first_words_omitted=True,supplied_individual_widths_counts_layout_page=True,
        target_cell_or_words_supplied_to_generation=False,original_parameters_changed=False,new_generation=True,
        inherited_forecast_algebra_maximum_delta=maximum,forecast_not_new_prospective_evidence=True)
