"""Exact cell/interior attribution of unchanged productive-profile forecasts.

No file I/O. The target cell is supplied only to the new conditional score.
Full-word observations alone update the original histories and latent identity.
"""
from fractions import Fraction
from math import fsum,log,isfinite
import numpy as np
from src.statistics.productive_profile_state import ProfileSchedules,productive_prior,lse
from src.statistics.factored_word_rows import FactoredPrior,compile_stock
from src.statistics.shared_vocabulary_reuse import MutationIndex
from src.statistics.hurdle_edge_cells_fast import fast_hurdle_cell_log_mass
from tools.productive_profile_oracle import prior as oracle_prior
from tools import productive_profile_study as old

VIEWS=old.VIEWS
MODELS=old.MODELS
CONTRASTS=old.CONTRASTS
COMPONENTS=('FULL','CELL','INTERIOR')


def mixture_log(logs,log_weights):
    assert len(logs)==len(log_weights)==2
    return lse([a+b for a,b in zip(logs,log_weights)])


def state_log_weights(state,audit):
    if audit:
        raw=state.totals();normalizer=lse(raw)
        return [x-normalizer for x in raw]
    return list(state.posterior)


def rebuild(archive,packet,split,folds,owned,audit,budget):
    assert archive['source_role']=='DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE'
    assert archive['protected_access'] is False and archive['raw_frames_preserved'] is True
    assert archive['original_MS_first_words_omitted'] is True
    assert archive['supplied_individual_widths_counts_layout_page'] is True
    assert archive['original_parameters_changed'] is False and packet['original_parameters_changed'] is False
    original=packet['original_models'];frames={};fits={}
    assert original['role']=='FROZEN_TRAIN_MODEL_DEFINITION' and original['protected_data_in_model_definitions'] is False
    assert original['alphabet']==list(old.base.ALPHABET)
    assert original['original_native_block_sha256']==('OWNED_INVENTED_NOT_NATIVE' if owned else '213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2')
    # Complete both witnesses' role checks before looking at lexical features.
    for vi,view in enumerate(VIEWS):
        rows=archive['views'][view]['frames']
        assert len(rows)==(682,1575)[vi] and len({r['locus'] for r in rows})==len(rows)
        assert rows==sorted(rows,key=lambda r:(r['page'],r['start'],r['locus']))
        for r in rows:
            assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages']
            assert r['fold']==folds[r['group']] and r['group'].startswith('OWN') is owned
        frames[view]=rows
    for vi,view in enumerate(VIEWS):
        rows=frames[view];fits[view]={}
        assert len({r['group'] for r in rows})==(43,45)[vi]
        assert sum(len(r['text'].split(' ')) for r in rows)==(5000,12676)[vi]
        assert old.base.digest(rows)==packet['frame_digests'][view]
        for r in rows:
            words=r['text'].split(' ');ix=r['source_word_indices']
            assert 1<=len(r['text'])<=512 and all(w and set(w)<=set(old.base.ALPHABET[:-1]) for w in words)
            assert len(ix)==len(words) and ix==sorted(set(ix)) and min(ix)>=1
        for fold in range(5):
            fitting=[r for r in rows if r['fold'] not in (fold,(fold+1)%5)]
            reserved=[r for r in rows if r['fold']==(fold+1)%5]
            held=[r for r in rows if r['fold']==fold]
            d=original['views'][view][str(fold)];definition=packet['profile_fits'][view][str(fold)]
            texts=[r['text']+' ' for r in fitting];stock=frozenset(w for r in fitting for w in r['text'].split(' '))
            assert stock==frozenset(d['stock']) and old.base.digest(texts)==d['original_model_input_sha256']
            assert old.base.digest(sorted(stock))==d['original_stock_sha256']
            for key,rs in (('train_groups',fitting),('reserve_groups',reserved),('held_train_groups',held)):
                assert sorted({r['group'] for r in rs})==sorted(d[key])
            common=oracle_prior(texts,texts,old.base.ALPHABET) if audit else FactoredPrior(texts,old.base.ALPHABET)
            assert np.max(abs(common.p-np.array(d['prior'])))<1e-12
            memberships=definition['fitting_class_groups'];a,b=(set(memberships[z]) for z in ('A','B'))
            assert not a&b and a|b<=set(d['train_groups'])
            profiles=[];ns=[]
            for zi,z in enumerate(('A','B')):
                members=[r for r in fitting if r['group'] in memberships[z]]
                assert sorted({r['group'] for r in members})==memberships[z]
                selected=[r['text']+' ' for r in members]
                support=dict(groups=len({r['group'] for r in members}),folds=len({r['fold'] for r in members}),words=sum(len(r['text'].split(' ')) for r in members))
                support['passes']=support['groups']>=5 and support['folds']==3 and support['words']>=100
                assert support==packet['class_support'][view][str(fold)][z] and support['passes']
                assert old.base.digest(sorted(selected))==definition['class_input_digests'][z]
                prior=oracle_prior(texts,selected,old.base.ALPHABET) if audit else productive_prior(common,selected)
                assert np.max(abs(prior.p-np.array(definition['profiles'][zi])))<1e-12
                profiles.append(prior);ns.append(support['groups'])
            fraction=Fraction(ns[0]+1,sum(ns)+2)
            assert str(fraction)==definition['mixture_prior_exact']
            assert definition['pooled_lower_order_shared'] and not definition['target_labels_used'] and definition['original_coefficients_unchanged']
            returned=packet['return_fits'][view][str(fold)]
            assert returned['records_sha256']==old.base.digest(reserved) and returned['support']['passes']
            assert all(returned['classes'][str(u)]['status']=='FINITE_OFFSET' for u in (0,1))
            fits[view][fold]=dict(prior=common,profiles=profiles,mixture_prior=[float(fraction),float(1-fraction)],
                stock=stock,compiled=compile_stock(stock,old.base.ALPHABET),light_index=MutationIndex(stock,old.base.ALPHABET,audit),
                vocabulary_offset=d['vocabulary_offset'],substitution_weights=d['substitution_weights'],
                return_offsets=[returned['classes'][str(u)]['offset'] for u in (0,1)])
            budget()
    return frames,fits


def forecast(records,fit,audit,budget):
    page=None;ledger=[];counters={}
    for r in records:
        if r['page']!=page:
            rows,memory=old.histories(fit,audit,True);states=ProfileSchedules(fit['mixture_prior'],audit);page=r['page']
        for row in rows:row.reset_context()
        states.begin_record()
        for j,word in enumerate(r['text'].split(' ')):
            laws=[old.reused.make_baseline(row,memory,fit,len(word),audit) for row in rows]
            logs=[float(law.log_probability(word)) for law in laws]
            cells=[fast_hurdle_cell_log_mass(law,word,audit,counters) for law in laws]
            assert all(isfinite(x) and x<=1e-8 for x in cells)
            assert all(w<=c+1e-8 for w,c in zip(logs,cells))
            states.states['WORD_RESET'].reset()
            cell_scores=[mixture_log(cells[:2],state_log_weights(states.states[m],audit)) for m in MODELS[:3]]+[cells[2]]
            full_scores=states.observe(logs[:2])+logs[2:]
            interior=[w-c for w,c in zip(full_scores,cell_scores)]
            assert all(x<=1e-8 for x in interior)
            if len(word)<=2:assert max(abs(x) for x in interior)<1e-8
            u=word not in fit['stock'];seen=[word in law.parts(int(u))[0] for law in laws];assert len(set(seen))==1
            ledger.append(dict(locus=r['locus'],position=j,width=len(word),unfamiliar=u,
                cell=[word[0],word[-1],u,seen[0]],scores={k:[x/log(2) for x in xs] for k,xs in zip(COMPONENTS,(full_scores,cell_scores,interior))}))
            for row in rows:row.observe_word(word)
            words=r['text'].split(' ');memory.observe(word,j+1<len(words));budget()
    return ledger,counters


def assess(book,vi,audit):
    panels={}
    for pi,panel in enumerate(('FULL','UNFAMILIAR')):
        selected={g:[w for w in r['words'] if panel=='FULL' or w['unfamiliar']] for g,r in book.items()}
        selected={g:ws for g,ws in selected.items() if ws}
        support=dict(groups=len(selected),words=sum(map(len,selected.values())));support['passes']=support['groups']>=20 and support['words']>=150
        components={}
        for ki,component in enumerate(COMPONENTS):
            tests={}
            for ci,(name,a,b) in enumerate(CONTRASTS):
                values={g:fsum(w['scores'][component][a]-w['scores'][component][b] for w in ws)/len(ws) for g,ws in selected.items()}
                tests[name]=old.base.estimate(values,2236100+100000*vi+10000*pi+100*ki+ci,.02,audit) if support['passes'] else dict(status='UNASSESSABLE')
            components[component]=tests
        panels[panel]=dict(support=support,components=components,
            widths_one_or_two=sum(w['width']<=2 for ws in selected.values() for w in ws))
    return panels


def verdict(views):
    if len(views)!=2 or not all(x['assessment']['UNFAMILIAR']['support']['passes'] for x in views.values()):return 'UNASSESSABLE_CONDITIONAL_INTERIOR'
    statuses=[x['assessment']['UNFAMILIAR']['components']['INTERIOR']['WORD_BASE']['status'] for x in views.values()]
    for status,name in (('POSITIVE','RESIDUAL_PRODUCTIVE_INTERIOR_GAIN'),('NEGATIVE','REFERENCE_INTERIOR_ADVANTAGE'),('EQUIVALENT','INTERIOR_GAIN_WITHIN_PRACTICAL_BAND')):
        if statuses==[status,status]:return name
    return 'OPEN_OR_MIXED_CONDITIONAL_INTERIOR'


def evaluate(archive,packet,split,folds,audit,owned,budget,checkpoint):
    frames,fits=rebuild(archive,packet,split,folds,owned,audit,budget);views={};maximum=0.
    for vi,view in enumerate(VIEWS):
        book={}
        for group in sorted({r['group'] for r in frames[view]}):
            records=[r for r in frames[view] if r['group']==group]
            words,counters=forecast(records,fits[view][folds[group]],audit,budget)
            previous=archive['views'][view]['book'][group]['words']
            assert len(words)==len(previous)
            for w,p in zip(words,previous):
                assert (w['locus'],w['position'],w['width'],w['unfamiliar'])==(p['locus'],p['position'],p['width'],p['unfamiliar'])
                maximum=max(maximum,max(abs(x-y) for x,y in zip(w['scores']['FULL'],p['scores'])))
                assert maximum<1e-8
            book[group]=dict(words=words,counters=counters,original_full_words=previous)
            checkpoint(dict(stage='GROUP_COMPLETE',view=view,group=group,words=len(words)))
        views[view]=dict(frames=frames[view],book=book,assessment=assess(book,vi,audit))
    return dict(source_role='DERIVED_TRAIN_PROFILE_CELL_ATTRIBUTION',protected_access=False,original_parameters_changed=False,
        supplied_target_cell_for_conditional_assessment=True,full_word_histories_unchanged=True,
        original_MS_first_words_omitted=True,raw_frames_preserved=True,views=views,outcome=verdict(views),
        original_full_score_maximum_delta=maximum,new_generation=False,old_generation_verdicts_regraded=False)


def parent_from_output(data):
    """Reconstruct the admitted parent projection from newly emitted evidence."""
    views={v:dict(frames=x['frames'],book={g:dict(words=r['original_full_words']) for g,r in x['book'].items()}) for v,x in data['views'].items()}
    return dict(source_role='DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE',protected_access=False,
        original_parameters_changed=False,raw_frames_preserved=True,original_MS_first_words_omitted=True,
        supplied_individual_widths_counts_layout_page=True,views=views)
