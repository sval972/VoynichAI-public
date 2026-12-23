"""Complete supplied-width comparison; no source-file I/O in this module."""
from collections import Counter
from math import fsum, log
from random import Random
import re

import numpy as np

from tools import E2211 as base
from tools.internal_template_pure_helpers import opportunity_inference
from tools import pair_class_accounting as pairs
from tools.internal_template_pure_helpers import FreshHurdleKernel
from src.statistics.factored_word_rows import FactoredPrior, FactoredWordRows, compile_stock
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory, MutationIndex, ReuseKernel
from tools.internal_template_pure_helpers import LiteralMemory
from src.statistics.template_identity import (TemplateIndex, ConstructionBudget, LogTemplateState,
    TemplateIdentityLaw, prior_proposal_log_mass, variable_opportunity)
from src.statistics.template_alpha import fit_alpha_precise

VIEWS=('ZL_EVA','IT_EVA')
MODELS=('WORD_RESET','RECORD','PAGE','BASE')
CONTRASTS=(('PAGE_RECORD',2,1),('PAGE_WORD',2,0),('RECORD_WORD',1,0),
           ('PAGE_BASE',2,3),('RECORD_BASE',1,3),('WORD_BASE',0,3))


class ReserveSupportError(RuntimeError):
    def __init__(self,support):
        super().__init__('Insufficient original reserve support')
        self.support=support


def make_baseline(rows,memory,fit,width,audit):
    fresh=FactoredVocabularyKernel(rows,fit['compiled'],width,audit)
    reuse=ReuseKernel(fresh,memory,fit['light_index'],audit,include_substitutions=False)
    return FreshHurdleKernel(reuse,fit['vocabulary_offset'],fit['return_offsets'],
                             fit['substitution_weights'],audit)


def new_history(fit,audit):
    return (CounterWordRows(fit['prior']) if audit else FactoredWordRows(fit['prior']),
            LiteralMemory() if audit else Memory())


def project(archive,packet,split,folds,owned,audit,budget):
    assert archive['source_role']=='DERIVED_TRAIN_COUNT_EXTENT_WIDTH_COMPARISON'
    assert archive['protected_access'] is False and archive['raw_frames_preserved'] is True
    assert archive['original_MS_first_words_omitted'] is True
    assert archive['supplied_counts_extents_layout'] is True
    assert archive['individual_widths_predicted'] is True
    assert archive['original_parameters_changed'] is False and archive['new_fits']==0
    assert packet['new_fits']==0 and packet['original_parameters_changed'] is False
    original=packet['original_models']
    assert original['role']=='FROZEN_TRAIN_MODEL_DEFINITION'
    assert original['protected_data_in_model_definitions'] is False
    assert original['alphabet']==list(base.ALPHABET)
    if not owned:
        assert original['original_native_block_sha256']=='213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2'
    else:
        assert original['original_native_block_sha256']=='OWNED_INVENTED_NOT_NATIVE'
    frames,fits={},{}
    construction=ConstructionBudget(budget)
    for vi,view in enumerate(VIEWS):
        records=archive['views'][view]['frames']
        assert len(records)==(682,1575)[vi]
        assert sum(len(r['text'].split(' ')) for r in records)==(5000,12676)[vi]
        assert len({r['group'] for r in records})==(43,45)[vi]
        assert records==sorted(records,key=lambda r:(r['page'],r['start'],r['locus']))
        assert len({r['locus'] for r in records})==len(records)
        assert packet['frame_digests'][view]==base.digest(records)
        for r in records:
            assert re.fullmatch(r'[A-Za-z0-9_]+',r['group'])
            if owned:assert r['group'].startswith('OWN')
            assert split[r['group']]['split']=='train'
            assert r['page'] in split[r['group']]['pages'] and folds[r['group']]==r['fold']
            assert 1<=len(r['text'])<=512 and '  ' not in r['text']
            words=r['text'].split(' ');indices=r['source_word_indices']
            assert all(w and set(w)<=set(base.ALPHABET[:-1]) for w in words)
            assert len(words)==len(indices) and indices==sorted(set(indices)) and min(indices)>=1
        frames[view]=records
    # Validate BOTH complete witnesses before any lexical fitting or calibration.
    reserve_support={}
    for view,records in frames.items():
        reserve_support[view]={}
        for fold in range(5):
            reserved=[r for r in records if r['fold']==(fold+1)%5]
            census=dict(groups=len({r['group'] for r in reserved}),
                        words=sum(len(r['text'].split(' ')) for r in reserved))
            census['passes']=census['groups']>=6 and census['words']>=200
            reserve_support[view][str(fold)]=census
    if not all(c['passes'] for v in reserve_support.values() for c in v.values()):
        raise ReserveSupportError(reserve_support)
    for view,records in frames.items():
        fits[view]={}
        for fold in range(5):
            fitting=[r for r in records if r['fold'] not in (fold,(fold+1)%5)]
            reserved=[r for r in records if r['fold']==(fold+1)%5]
            held=[r for r in records if r['fold']==fold]
            counts=Counter(w for r in fitting for w in r['text'].split(' '))
            texts=[r['text']+' ' for r in fitting]
            definition=original['views'][view][str(fold)]
            stock=frozenset(counts)
            assert stock==frozenset(definition['stock'])
            assert base.digest(sorted(stock))==definition['original_stock_sha256']
            assert base.digest(texts)==definition['original_model_input_sha256']
            for key,rows in (('train_groups',fitting),('reserve_groups',reserved),('held_train_groups',held)):
                assert sorted({r['group'] for r in rows})==sorted(definition[key])
            returned=packet['return_fits'][view][str(fold)]
            assert returned['records_sha256']==base.digest(reserved) and returned['support']['passes'] is True
            assert all(returned['classes'][str(u)]['status']=='FINITE_OFFSET' for u in (0,1))
            prior=FactoredPrior(texts,base.ALPHABET,audit)
            assert np.max(abs(prior.p-np.array(definition['prior'])))<1e-12
            prior.p.flags.writeable=False
            fit=dict(prior=prior,stock=stock,compiled=compile_stock(stock,base.ALPHABET),
                light_index=MutationIndex(stock,base.ALPHABET,audit),
                vocabulary_offset=definition['vocabulary_offset'],
                substitution_weights=definition['substitution_weights'],
                return_offsets=[returned['classes'][str(u)]['offset'] for u in (0,1)],
                templates=TemplateIndex(counts,audit,construction),fold=fold)
            fit['alpha_fit']=reserve_alpha(reserved,fit,audit,budget)
            fits[view][fold]=fit
            budget()
    return frames,fits,dict(construction.used)


def reserve_alpha(records,fit,audit,budget):
    denominators=Counter()
    for r in records:denominators[r['group']]+=len(r['text'].split(' '))
    assert len(denominators)>=6 and sum(denominators.values())>=200,'reserve support'
    page=None;cache=[];weights=[]
    for r in records:
        if r['page']!=page:
            rows,memory=new_history(fit,audit);page=r['page']
        rows.reset_context();words=r['text'].split(' ')
        for wi,w in enumerate(words):
            baseline=make_baseline(rows,memory,fit,len(w),audit)
            cache.append([float(baseline.log_probability(w)),
                float(prior_proposal_log_mass(baseline,fit['templates'],w,audit))])
            weights.append(1/denominators[r['group']])
            rows.observe_word(w);memory.observe(w,wi+1<len(words));budget()
    result=fit_alpha_precise(cache,weights)
    result.update(records_sha256=base.digest(records),denominators=dict(denominators),
                  cached_pairs=[[b,g if np.isfinite(g) else None] for b,g in cache],
                  zero_proposal_log_density_encoded_as_null=True,weights=weights)
    return result


def support_before_effects(archive,frames,fits,audit,budget):
    panels={}
    for view,records in frames.items():
        variable,unknown=Counter(),Counter();page=None
        for r in records:
            fit=fits[view][r['fold']]
            if r['page']!=page:
                rows,memory=new_history(fit,audit);page=r['page']
            rows.reset_context();words=r['text'].split(' ')
            old=archive['views'][view]['book'][r['group']]['forecasts']
            by_locus={p['locus']:p for p in old}
            for wi,w in enumerate(words):
                baseline=make_baseline(rows,memory,fit,len(w),audit)
                assert abs(baseline.log_probability(w)-by_locus[r['locus']]['words'][wi]['common_body_log'])<1e-8
                variable[r['group']]+=int(variable_opportunity(baseline,fit['templates'],w,audit))
                unknown[r['group']]+=int(w not in fit['stock'])
                rows.observe_word(w);memory.observe(w,wi+1<len(words));budget()
        variable_groups=sum(n>0 for n in variable.values());unknown_groups=sum(n>0 for n in unknown.values())
        panel=dict(variable_positions=sum(variable.values()),variable_groups=variable_groups,
                   unfamiliar_words=sum(unknown.values()),unfamiliar_groups=unknown_groups,
                   variable_by_group=dict(variable),unfamiliar_by_group=dict(unknown))
        panel['passes']=(panel['variable_positions']>=150 and variable_groups>=20 and
                         panel['unfamiliar_words']>=150 and unknown_groups>=20)
        panels[view]=panel
    return panels


def forecast(records,fit,audit,budget):
    page=None;ledgers=[]
    for r in records:
        if r['page']!=page:
            rows,memory=new_history(fit,audit)
            states=[LogTemplateState(fit['templates'].prior) for _ in range(3)]
            page=r['page']
        rows.reset_context();states[1].reset();words=r['text'].split(' ')
        for wi,w in enumerate(words):
            states[0].reset()
            baseline=make_baseline(rows,memory,fit,len(w),audit)
            scores=[]
            for state in states:
                law=TemplateIdentityLaw(baseline,fit['templates'],state,fit['alpha_fit']['alpha'],audit)
                scores.append(float(law.observe(w)/log(2)))
            scores.append(float(baseline.log_probability(w)/log(2)))
            ledgers.append(dict(locus=r['locus'],position=wi,width=len(w),scores=scores,
                unfamiliar=w not in fit['stock'],qualified_seen=w in baseline.parts(int(w not in fit['stock']))[0]))
            rows.observe_word(w);memory.observe(w,wi+1<len(words));budget()
    return ledgers


def schedule(records):
    return [dict(page=r['page'],locus=r['locus'],widths=[len(w) for w in r['text'].split(' ')]) for r in records]


def draw(supplied,fit,mode,seed,audit,budget):
    assert mode in MODELS[:3]
    rng,page,texts=Random(seed),None,[]
    for r in supplied:
        assert set(r)=={'page','locus','widths'}
        if r['page']!=page:
            rows,memory=new_history(fit,audit)
            state=LogTemplateState(fit['templates'].prior);page=r['page']
        rows.reset_context()
        if mode=='RECORD':state.reset()
        words=[]
        for wi,width in enumerate(r['widths']):
            if mode=='WORD_RESET':state.reset()
            baseline=make_baseline(rows,memory,fit,width,audit)
            law=TemplateIdentityLaw(baseline,fit['templates'],state,fit['alpha_fit']['alpha'],audit)
            word=law.draw(rng);law.observe(word)
            assert len(word)==width
            words.append(word);rows.observe_word(word);memory.observe(word,wi+1<len(r['widths']));budget()
        texts.append(' '.join(words))
    return texts


def assess(book,vi,audit,budget):
    panels={}
    for pi,panel in enumerate(('FULL','UNFAMILIAR')):
        selected={g:[w for w in r['words'] if panel=='FULL' or w['unfamiliar']] for g,r in book.items()}
        selected={g:words for g,words in selected.items() if words}
        support=dict(groups=len(selected),words=sum(len(w) for w in selected.values()))
        support['passes']=support['groups']>=20 and support['words']>=150
        tests={}
        for ci,(name,a,b) in enumerate(CONTRASTS):
            values={g:fsum(w['scores'][a]-w['scores'][b] for w in words)/len(words) for g,words in selected.items()}
            tests[name]=base.estimate(values,2234100+100000*vi+1000*pi+ci,.02,audit) if support['passes'] else dict(status='UNASSESSABLE')
        panels[panel]=dict(support=support,tests=tests)
    actual=np.mean([base.rates(r['observed']) for r in book.values()],axis=0)
    generation={}
    for mi,mode in enumerate(MODELS):
        cohorts=np.array([np.mean([base.rates(r['generation'][mode][d]['moments']) for r in book.values()],axis=0) for d in range(19)])
        tests={}
        for i,(metric,margin) in enumerate(zip(base.METRICS,base.MARGINS)):
            lo,hi,mean=float(cohorts[:,i].min()),float(cohorts[:,i].max()),float(cohorts[:,i].mean())
            tests[metric]=dict(actual=float(actual[i]),mean=mean,range=[lo,hi],margin=margin,
                              supplied=i==0,passes=bool(lo<=actual[i]<=hi and abs(mean-actual[i])<=margin))
        raw=all(tests[m]['passes'] for m in base.METRICS[1:])
        standardized=opportunity_inference(book,mode,2234200+100000*vi+mi,audit,budget) if mode!='BASE' else None
        generation[mode]=dict(tests=tests,raw_joint=raw,standardized_near=standardized,
            conditional_joint=raw and standardized is not None and standardized['status']=='EQUIVALENT',
            inherited_fixed_width_reference=mode=='BASE')
    return dict(forecasts=panels,generation=generation)


def verdict(views):
    if len(views)!=2 or not all(v['support']['passes'] for v in views.values()):
        return 'UNASSESSABLE_INTERNAL_TEMPLATE_OPPORTUNITIES'
    a=[v['assessment'] for v in views.values()]
    if not all(x['forecasts']['FULL']['support']['passes'] and x['forecasts']['UNFAMILIAR']['support']['passes'] for x in a):
        return 'UNASSESSABLE_INTERNAL_TEMPLATE_FORECASTS'
    def both(name,status):return all(x['forecasts']['FULL']['tests'][name]['status']==status for x in a)
    winner=None
    if both('PAGE_RECORD','POSITIVE') and both('PAGE_WORD','POSITIVE') and both('PAGE_BASE','POSITIVE'):
        winner='PAGE'
    elif both('PAGE_RECORD','NEGATIVE') and both('RECORD_WORD','POSITIVE') and both('RECORD_BASE','POSITIVE'):
        winner='RECORD'
    elif both('PAGE_WORD','NEGATIVE') and both('RECORD_WORD','NEGATIVE') and both('WORD_BASE','POSITIVE'):
        winner='WORD_RESET'
    if winner:
        guard={'PAGE':'PAGE_BASE','RECORD':'RECORD_BASE','WORD_RESET':'WORD_BASE'}[winner]
        qualified=all(x['generation'][winner]['conditional_joint'] and
            x['forecasts']['UNFAMILIAR']['tests'][guard]['status'] in ('POSITIVE','EQUIVALENT') for x in a)
        return winner+('_PREDICTIVE_AND_CONDITIONAL_JOINT' if qualified else '_PREDICTIVE_ONLY')
    return 'OPEN_OR_MIXED_INTERNAL_TEMPLATE_STATE'


def evaluate(archive,packet,split,folds,audit,owned,budget,checkpoint,seal,save_cohort):
    try:
        frames,fits,cost=project(archive,packet,split,folds,owned,audit,budget)
    except ReserveSupportError as error:
        seal(dict(original_models=packet['original_models'],return_fits=packet['return_fits'],
                  template_fits={},new_alpha_scalars=0,original_parameters_changed=False,
                  frame_digests=packet['frame_digests'],reserve_support=error.support))
        return dict(outcome='UNASSESSABLE_INTERNAL_TEMPLATE_RESERVE',views={},support=error.support,
                    gate_frames={v:archive['views'][v]['frames'] for v in VIEWS},
                    source_role='DERIVED_TRAIN_INTERNAL_TEMPLATE_IDENTITY',protected_access=False)
    definitions={v:{str(f):dict(template_index=x['templates'].definition(),alpha_fit=x['alpha_fit'])
                    for f,x in values.items()} for v,values in fits.items()}
    checkpoint(dict(stage='CONSTRUCTION_IMPLEMENTATION_COST',cost=cost))
    sealed=dict(original_models=packet['original_models'],return_fits=packet['return_fits'],
                template_fits=definitions,construction_census={k:cost.get(k,0) for k in ('families','assignments')},new_alpha_scalars=10,
                original_parameters_changed=False,frame_digests=packet['frame_digests'])
    seal(sealed)
    support=support_before_effects(archive,frames,fits,audit,budget)
    if not all(s['passes'] for s in support.values()):
        return dict(outcome='UNASSESSABLE_INTERNAL_TEMPLATE_OPPORTUNITIES',views={},support=support,
                    gate_frames=frames,
                    source_role='DERIVED_TRAIN_INTERNAL_TEMPLATE_IDENTITY',protected_access=False)
    views={}
    for vi,view in enumerate(VIEWS):
        book={};groups=sorted({r['group'] for r in frames[view]})
        for gi,group in enumerate(groups):
            records=[r for r in frames[view] if r['group']==group];fit=fits[view][folds[group]]
            words=forecast(records,fit,audit,budget)
            observed=base.moments(records,[r['text'] for r in records],fit['stock'],audit)
            old=archive['views'][view]['book'][group]
            assert observed==old['observed'] and len(old['old_fixed_width_H_FRESH'])==19
            generated={'BASE':old['old_fixed_width_H_FRESH']}
            supplied=schedule(records)
            for mi,mode in enumerate(MODELS[:3]):
                generated[mode]=[]
                for draw_index in range(19):
                    seed=2234000+100000*vi+10000*folds[group]+100*gi+1000000*mi+draw_index
                    texts=draw(supplied,fit,mode,seed,audit,budget)
                    moments=base.moments(records,texts,fit['stock'],audit)
                    assert [moments[i] for i in (0,1,3,6)]==[observed[i] for i in (0,1,3,6)]
                    counted=pairs.pair_counts(texts,fit['stock'],audit)
                    output=save_cohort(view,group,mode,draw_index,texts)
                    generated[mode].append(dict(moments=moments,pairs=counted,
                        sha256=base.digest(texts),seed=seed,output=output))
                    checkpoint(dict(stage='COHORT_COMPLETE',view=view,group=group,model=mode,draw=draw_index))
            book[group]=dict(fold=folds[group],records=len(records),words=words,observed=observed,
                observed_pairs=pairs.pair_counts([r['text'] for r in records],fit['stock'],audit),generation=generated)
            checkpoint(dict(stage='GROUP_COMPLETE',view=view,group=group))
        views[view]=dict(frames=frames[view],book=book,support=support[view],assessment=assess(book,vi,audit,budget))
    return dict(outcome=verdict(views),views=views,source_role='DERIVED_TRAIN_INTERNAL_TEMPLATE_IDENTITY',
        protected_access=False,raw_frames_preserved=True,original_MS_first_words_omitted=True,
        supplied_individual_widths_counts_layout_page=True,target_edges_classes_returns_predicted_and_paid=True,
        target_page_inventory_supplied=False,target_hand_section_Currier_labels_supplied=False,
        original_parameters_changed=False,new_alpha_scalars=10,pristine_confirmation=False,
        old_reference_verdicts_regraded=False)
