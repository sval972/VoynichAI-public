"""Complete productive-profile comparison; source I/O belongs to the runner."""
from collections import Counter
from fractions import Fraction
from math import fsum,log
from random import Random
import numpy as np

from tools import internal_template_study as reused
from src.statistics.productive_profile_state import (
    productive_prior,ProfileSchedules,ProfileFilter,DirectProfileFilter)
from src.statistics.factored_word_rows import FactoredPrior,FactoredWordRows,compile_stock
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.shared_vocabulary_reuse import Memory,MutationIndex
from tools.internal_template_pure_helpers import LiteralMemory,opportunity_inference
from tools import pair_class_accounting as pairs

base=reused.base
VIEWS=('ZL_EVA','IT_EVA')
MODELS=('WORD_RESET','RECORD','PAGE','BASE')
CONTRASTS=reused.CONTRASTS


def project(archive,packet,classes,split,folds,owned,audit,budget):
    assert archive['source_role']=='DERIVED_TRAIN_INTERNAL_TEMPLATE_IDENTITY'
    assert archive['protected_access'] is False and archive['raw_frames_preserved'] is True
    assert archive['original_MS_first_words_omitted'] is True
    assert archive['supplied_individual_widths_counts_layout_page'] is True
    assert classes['role']==('OWNED_INVENTED_PROFILE_CLASSGROUP_DEFINITION' if owned else 'FROZEN_TRAIN_PROFILE_CLASSGROUP_DEFINITION')
    original=packet['original_models'];frames={};support={};fits={}
    assert original['role']=='FROZEN_TRAIN_MODEL_DEFINITION'
    assert original['protected_data_in_model_definitions'] is False
    assert original['alphabet']==list(base.ALPHABET)
    if not owned:assert original['original_native_block_sha256']=='213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2'
    else:assert original['original_native_block_sha256']=='OWNED_INVENTED_NOT_NATIVE'
    # Complete BOTH witnesses' role/identity checks before lexical feature design.
    for vi,v in enumerate(VIEWS):
        rows=archive['views'][v]['frames'];assert len(rows)==(682,1575)[vi]
        assert len({r['locus'] for r in rows})==len(rows)
        assert rows==sorted(rows,key=lambda r:(r['page'],r['start'],r['locus']))
        cg=classes['views'][v];assert set(cg['train_groups'])=={r['group'] for r in rows}
        a,b=map(set,(cg['class_groups']['A'],cg['class_groups']['B']))
        assert not a&b and a|b<=set(cg['train_groups'])
        for r in rows:
            assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages']
            assert r['fold']==folds[r['group']]
            if owned:assert r['group'].startswith('OWN')
            else:assert not r['group'].startswith('OWN')
        frames[v]=rows
    for vi,v in enumerate(VIEWS):
        rows=frames[v];support[v]={}
        assert sum(len(r['text'].split(' ')) for r in rows)==(5000,12676)[vi]
        assert len({r['group'] for r in rows})==(43,45)[vi]
        assert base.digest(rows)==packet['frame_digests'][v]
        for r in rows:
            words=r['text'].split(' ');ix=r['source_word_indices']
            assert 1<=len(r['text'])<=512 and all(w and set(w)<=set(base.ALPHABET[:-1]) for w in words)
            assert len(ix)==len(words) and ix==sorted(set(ix)) and min(ix)>=1
        cg=classes['views'][v]['class_groups']
        for f in range(5):
            fitting=[r for r in rows if r['fold'] not in (f,(f+1)%5)]
            support[v][str(f)]={}
            for z in ('A','B'):
                selected=[r for r in fitting if r['group'] in cg[z]]
                s=dict(groups=len({r['group'] for r in selected}),folds=len({r['fold'] for r in selected}),
                       words=sum(len(r['text'].split(' ')) for r in selected))
                s['passes']=s['groups']>=5 and s['folds']==3 and s['words']>=100
                support[v][str(f)][z]=s
    if not all(s['passes'] for x in support.values() for y in x.values() for s in y.values()):
        return frames,{},support
    for v,rows in frames.items():
        fits[v]={};cg=classes['views'][v]['class_groups']
        for f in range(5):
            fitting=[r for r in rows if r['fold'] not in (f,(f+1)%5)]
            reserved=[r for r in rows if r['fold']==(f+1)%5]
            held=[r for r in rows if r['fold']==f]
            d=original['views'][v][str(f)];texts=[r['text']+' ' for r in fitting]
            stock=frozenset(w for r in fitting for w in r['text'].split(' '))
            assert stock==frozenset(d['stock'])
            assert base.digest(sorted(stock))==d['original_stock_sha256']
            assert base.digest(texts)==d['original_model_input_sha256']
            for k,x in (('train_groups',fitting),('reserve_groups',reserved),('held_train_groups',held)):
                assert sorted({r['group'] for r in x})==sorted(d[k])
            returned=packet['return_fits'][v][str(f)]
            assert returned['records_sha256']==base.digest(reserved) and returned['support']['passes']
            assert all(returned['classes'][str(u)]['status']=='FINITE_OFFSET' for u in (0,1))
            prior=FactoredPrior(texts,base.ALPHABET,audit)
            assert np.max(abs(prior.p-np.array(d['prior'])))<1e-12
            prior.p.flags.writeable=False
            selected={z:[r['text']+' ' for r in (reversed(fitting) if audit else fitting) if r['group'] in cg[z]] for z in ('A','B')}
            profiles=[productive_prior(prior,selected[z],audit) for z in ('A','B')]
            ns=[support[v][str(f)][z]['groups'] for z in ('A','B')]
            fraction=Fraction(ns[0]+1,sum(ns)+2)
            fit=dict(prior=prior,profiles=profiles,mixture_prior=[float(fraction),float(1-fraction)],
                     mixture_prior_exact=str(fraction),stock=stock,compiled=compile_stock(stock,base.ALPHABET),
                     light_index=MutationIndex(stock,base.ALPHABET,audit),vocabulary_offset=d['vocabulary_offset'],
                     substitution_weights=d['substitution_weights'],
                     return_offsets=[returned['classes'][str(u)]['offset'] for u in (0,1)],fold=f)
            fit['definition']=dict(mixture_prior_exact=str(fraction),fitting_class_groups={z:sorted(set(cg[z])&set(d['train_groups'])) for z in ('A','B')},
                                   class_input_digests={z:base.digest(sorted(selected[z])) for z in ('A','B')},
                                   profiles=[p.p.tolist() for p in profiles],pooled_lower_order_shared=True,
                                   target_labels_used=False,original_coefficients_unchanged=True)
            fits[v][f]=fit;budget()
    return frames,fits,support


def histories(fit,audit,include_base=False):
    priors=fit['profiles']+([fit['prior']] if include_base else [])
    return [CounterWordRows(p) if audit else FactoredWordRows(p) for p in priors],(LiteralMemory() if audit else Memory())


def forecast(records,fit,audit,budget):
    page=None;ledger=[]
    for r in records:
        if r['page']!=page:
            rows,memory=histories(fit,audit,True);states=ProfileSchedules(fit['mixture_prior'],audit);page=r['page']
        for row in rows:row.reset_context()
        states.begin_record();words=r['text'].split(' ')
        for j,w in enumerate(words):
            laws=[reused.make_baseline(row,memory,fit,len(w),audit) for row in rows]
            logs=[float(law.log_probability(w)) for law in laws]
            scores=states.observe(logs[:2])+logs[2:]
            ledger.append(dict(locus=r['locus'],position=j,width=len(w),scores=[x/log(2) for x in scores],
                               component_logs=logs[:2],unfamiliar=w not in fit['stock']))
            for row in rows:row.observe_word(w)
            memory.observe(w,j+1<len(words));budget()
    return ledger


def draw(supplied,fit,mode,seed,audit,budget):
    assert mode in MODELS[:3];rng=Random(seed);page=None;texts=[]
    filter_class=DirectProfileFilter if audit else ProfileFilter
    for r in supplied:
        assert set(r)=={'page','locus','widths'}
        if r['page']!=page:
            rows,memory=histories(fit,audit);state=filter_class(fit['mixture_prior']);page=r['page']
        for row in rows:row.reset_context()
        if mode=='RECORD':state.reset()
        words=[]
        for j,width in enumerate(r['widths']):
            if mode=='WORD_RESET':state.reset()
            laws=[reused.make_baseline(row,memory,fit,width,audit) for row in rows]
            z=rng.choices((0,1),weights=state.weights(),k=1)[0]
            word=laws[z].draw(rng)
            assert len(word)==width
            state.observe([float(law.log_probability(word)) for law in laws])
            words.append(word)
            for row in rows:row.observe_word(word)
            memory.observe(word,j+1<len(r['widths']));budget()
        texts.append(' '.join(words))
    return texts


def assess(book,vi,audit,budget):
    panels={}
    for pi,panel in enumerate(('FULL','UNFAMILIAR')):
        selected={g:[w for w in r['words'] if panel=='FULL' or w['unfamiliar']] for g,r in book.items()}
        selected={g:ws for g,ws in selected.items() if ws}
        support=dict(groups=len(selected),words=sum(map(len,selected.values())))
        support['passes']=support['groups']>=20 and support['words']>=150
        tests={}
        for ci,(name,a,b) in enumerate(CONTRASTS):
            values={g:fsum(w['scores'][a]-w['scores'][b] for w in ws)/len(ws) for g,ws in selected.items()}
            tests[name]=base.estimate(values,2235100+100000*vi+1000*pi+ci,.02,audit) if support['passes'] else dict(status='UNASSESSABLE')
        panels[panel]=dict(support=support,tests=tests)
    actual=np.mean([base.rates(r['observed']) for r in book.values()],axis=0)
    generation={}
    for mi,mode in enumerate(MODELS):
        cohorts=np.array([np.mean([base.rates(r['generation'][mode][d]['moments']) for r in book.values()],axis=0) for d in range(19)])
        tests={}
        for i,(metric,margin) in enumerate(zip(base.METRICS,base.MARGINS)):
            lo,hi,mean=float(cohorts[:,i].min()),float(cohorts[:,i].max()),float(cohorts[:,i].mean())
            tests[metric]=dict(actual=float(actual[i]),mean=mean,range=[lo,hi],margin=margin,supplied=i==0,
                               passes=bool(lo<=actual[i]<=hi and abs(mean-actual[i])<=margin))
        raw=all(tests[m]['passes'] for m in base.METRICS[1:])
        standardized=opportunity_inference(book,mode,2235200+100000*vi+mi,audit,budget) if mode!='BASE' else None
        generation[mode]=dict(tests=tests,raw_joint=raw,standardized_near=standardized,
                              conditional_joint=raw and standardized is not None and standardized['status']=='EQUIVALENT',
                              inherited_fixed_width_reference=mode=='BASE')
    return dict(forecasts=panels,generation=generation)


def verdict(views):
    if len(views)!=2 or not all(v['support_passes'] for v in views.values()):return 'UNASSESSABLE_PRODUCTIVE_PROFILE_CLASSES'
    a=[v['assessment'] for v in views.values()]
    if not all(x['forecasts'][p]['support']['passes'] for x in a for p in ('FULL','UNFAMILIAR')):
        return 'UNASSESSABLE_PRODUCTIVE_PROFILE_FORECASTS'
    def both(name,status,panels=('FULL',)):
        return all(x['forecasts'][p]['tests'][name]['status']==status for x in a for p in panels)
    def guard(name):return all(x['forecasts']['UNFAMILIAR']['tests'][name]['status'] in ('POSITIVE','EQUIVALENT') for x in a)
    panels=('FULL','UNFAMILIAR');winner=None
    if both('PAGE_RECORD','POSITIVE',panels) and both('PAGE_WORD','POSITIVE') and both('PAGE_BASE','POSITIVE') and guard('PAGE_BASE'):winner='PAGE'
    elif both('PAGE_RECORD','NEGATIVE',panels) and both('RECORD_WORD','POSITIVE') and both('RECORD_BASE','POSITIVE') and guard('RECORD_BASE'):winner='RECORD'
    elif both('PAGE_WORD','NEGATIVE',panels) and both('RECORD_WORD','NEGATIVE',panels) and both('WORD_BASE','POSITIVE') and guard('WORD_BASE'):winner='WORD_RESET'
    if winner:
        joint=all(x['generation'][winner]['conditional_joint'] for x in a)
        return winner+('_PREDICTIVE_AND_CONDITIONAL_JOINT' if joint else '_PREDICTIVE_ONLY')
    if both('PAGE_RECORD','EQUIVALENT',panels):return 'PERSISTENCE_WITHIN_PRACTICAL_BAND'
    return 'OPEN_OR_MIXED_PRODUCTIVE_PROFILE_STATE'


def evaluate(archive,packet,split,folds,audit,owned,budget,checkpoint,seal,save_cohort,class_definition):
    frames,fits,support=project(archive,packet,class_definition,split,folds,owned,audit,budget)
    definitions={v:{str(f):fit['definition'] for f,fit in fs.items()} for v,fs in fits.items()}
    seal(dict(original_models=packet['original_models'],return_fits=packet['return_fits'],
              profile_fits=definitions,new_profile_priors=20 if fits else 0,original_parameters_changed=False,
              class_support=support,frame_digests=packet['frame_digests']))
    if not fits:
        return dict(outcome='UNASSESSABLE_PRODUCTIVE_PROFILE_CLASSES',views={},class_support=support,
                    gate_frames=frames,source_role='DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE',protected_access=False)
    views={}
    for vi,v in enumerate(VIEWS):
        book={};groups=sorted({r['group'] for r in frames[v]})
        for gi,g in enumerate(groups):
            records=[r for r in frames[v] if r['group']==g];fit=fits[v][folds[g]]
            words=forecast(records,fit,audit,budget)
            observed=base.moments(records,[r['text'] for r in records],fit['stock'],audit)
            old=archive['views'][v]['book'][g]
            assert observed==old['observed'] and len(old['generation']['BASE'])==19
            # Newly emitted aggregates preserve the original fixed-width BASE;
            # older capsules and original inputs are never opened here.
            generated={'BASE':old['generation']['BASE']}
            supplied=reused.schedule(records)
            for mi,mode in enumerate(MODELS[:3]):
                generated[mode]=[]
                for di in range(19):
                    seed=2235000+100000*vi+10000*folds[g]+100*gi+1000000*mi+di
                    texts=draw(supplied,fit,mode,seed,audit,budget)
                    moments=base.moments(records,texts,fit['stock'],audit)
                    assert [moments[i] for i in (0,1,3,6)]==[observed[i] for i in (0,1,3,6)]
                    counted=pairs.pair_counts(texts,fit['stock'],audit)
                    output=save_cohort(v,g,mode,di,texts)
                    generated[mode].append(dict(moments=moments,pairs=counted,sha256=base.digest(texts),seed=seed,output=output))
                    checkpoint(dict(stage='COHORT_COMPLETE',view=v,group=g,model=mode,draw=di))
            book[g]=dict(fold=folds[g],records=len(records),words=words,observed=observed,
                         observed_pairs=pairs.pair_counts([r['text'] for r in records],fit['stock'],audit),generation=generated)
            checkpoint(dict(stage='GROUP_COMPLETE',view=v,group=g))
        views[v]=dict(frames=frames[v],book=book,class_support=support[v],support_passes=True,
                      assessment=assess(book,vi,audit,budget))
    return dict(outcome=verdict(views),views=views,source_role='DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE',
                protected_access=False,raw_frames_preserved=True,original_MS_first_words_omitted=True,
                supplied_individual_widths_counts_layout_page=True,target_edges_classes_returns_predicted_and_paid=True,
                target_page_inventory_supplied=False,target_hand_section_Currier_labels_supplied=False,
                original_parameters_changed=False,new_profile_priors=20,pristine_confirmation=False,
                old_reference_verdicts_regraded=False,original_E1507_full_counts_used_for_fitting=False)
