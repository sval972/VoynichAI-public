"""Common physical-location refitting and crossed TRAIN near calibration; no I/O."""
from fractions import Fraction
from math import comb,fsum
from src.statistics.factored_word_rows import FactoredPrior,compile_stock
from src.statistics.productive_profile_state import productive_prior
from src.statistics.shared_vocabulary_reuse import MutationIndex
from tools.productive_profile_oracle import prior as oracle_prior
from tools import prefix_near_study as qualified

VIEWS=('ZL_EVA','IT_EVA')

def match_locations(frames,split,folds,audit=False):
    # Complete BOTH role checks before feature/body inspection.
    for v in VIEWS:
        seen=set()
        for r in frames[v]:
            k=(r['page'],r['locus'])
            assert k not in seen;seen.add(k)
            assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages']
            assert r['fold']==folds[r['group']]
    if not audit:
        books={v:{(r['page'],r['locus']):r for r in frames[v]} for v in VIEWS}
        keys=sorted(set(books[VIEWS[0]])&set(books[VIEWS[1]]))
        pairs=[(books[VIEWS[0]][k],books[VIEWS[1]][k]) for k in keys]
    else:
        left,right=([r for r in sorted(frames[v],key=lambda r:(r['page'],r['locus']))] for v in VIEWS)
        i=j=0;pairs=[]
        while i<len(left) and j<len(right):
            a,b=left[i],right[j];ka=(a['page'],a['locus']);kb=(b['page'],b['locus'])
            if ka==kb:pairs.append((a,b));i+=1;j+=1
            elif ka<kb:i+=1
            else:j+=1
    for a,b in pairs:assert (a['group'],a['fold'],a['page'])==(b['group'],b['fold'],b['page'])
    keep={(a['page'],a['locus']) for a,b in pairs}
    matched={v:sorted([r for r in frames[v] if (r['page'],r['locus']) in keep],key=lambda r:(r['page'],r['start'],r['locus'])) for v in VIEWS}
    disposition={v:[dict(page=r['page'],locus=r['locus'],group=r['group'],fold=r['fold'],matched=(r['page'],r['locus']) in keep) for r in frames[v]] for v in VIEWS}
    assert all(len(matched[v])==len(pairs) for v in VIEWS)
    return matched,disposition

def consensus_classes(packet,groups):
    labels={}
    for v in VIEWS:
        observed={g:set() for g in groups}
        for d in packet['profile_fits'][v].values():
            for z in ('A','B'):
                for g in d['fitting_class_groups'][z]:
                    if g in observed:observed[g].add(z)
        assert all(len(x)<=1 for x in observed.values()),'Conflicting within-witness class provenance'
        labels[v]={g:next(iter(z)) if z else None for g,z in observed.items()}
    common={g:labels[VIEWS[0]][g] if labels[VIEWS[0]][g]==labels[VIEWS[1]][g] else None for g in groups}
    return labels,common

def common_fit(rows,labels,fold,alphabet,substitution_weights,audit,reserve_vocabulary,reserve_return,budget):
    fitting=[r for r in rows if r['fold'] not in (fold,(fold+1)%5)]
    reserve=[r for r in rows if r['fold']==(fold+1)%5]
    held=[r for r in rows if r['fold']==fold]
    fg,rg,hg=({r['group'] for r in rs} for rs in (fitting,reserve,held))
    assert not fg&rg and not fg&hg and not rg&hg
    texts=[r['text']+' ' for r in fitting]
    support={};selected={}
    for z in ('A','B'):
        members=[r for r in fitting if labels[r['group']]==z]
        selected[z]=[r['text']+' ' for r in members]
        s=dict(groups=len({r['group'] for r in members}),folds=len({r['fold'] for r in members}),words=sum(len(r['text'].split(' ')) for r in members))
        s['passes']=s['groups']>=5 and s['folds']==3 and s['words']>=100;support[z]=s
    reserve_support=dict(groups=len(rg),words=sum(len(r['text'].split(' ')) for r in reserve))
    reserve_support['passes']=reserve_support['groups']>=6 and reserve_support['words']>=200
    if not all(x['passes'] for x in support.values()) or not reserve_support['passes']:
        return None,dict(status='UNASSESSABLE_FIT_SUPPORT',classes=support,reserve=reserve_support)
    common=oracle_prior(texts,texts,alphabet) if audit else FactoredPrior(texts,alphabet)
    profiles=[oracle_prior(texts,selected[z],alphabet) if audit else productive_prior(common,selected[z]) for z in ('A','B')]
    stock=frozenset(w for r in fitting for w in r['text'].split(' '));compiled=compile_stock(stock,alphabet)
    vocabulary=reserve_vocabulary(reserve,common,stock,compiled,audit,budget)
    if vocabulary['status']!='FINITE_OFFSET':return None,dict(status='UNASSESSABLE_VOCABULARY',vocabulary=vocabulary)
    fraction=Fraction(support['A']['groups']+1,support['A']['groups']+support['B']['groups']+2)
    # Preserve original constructor bookkeeping. These weights are ignored by
    # HURDLE_FRESH probability; prove invariance. No edited-identity law tested.
    fit=dict(prior=common,profiles=profiles,mixture_prior=[float(fraction),float(1-fraction)],stock=stock,compiled=compiled,light_index=MutationIndex(stock,alphabet,audit),vocabulary_offset=vocabulary['offset'],substitution_weights=list(substitution_weights))
    returns=reserve_return(reserve,fit,audit,budget)
    if not returns['support']['passes'] or any(x['status']!='FINITE_OFFSET' for x in returns['classes'].values()):
        return None,dict(status='UNASSESSABLE_RETURN',returns=returns)
    fit['return_offsets']=[returns['classes'][str(u)]['offset'] for u in (0,1)]
    for p in [common]+profiles:p.p.flags.writeable=False
    definition=dict(status='FIT_READY',fold=fold,fitting_groups=sorted(fg),reserve_groups=sorted(rg),query_groups=sorted(hg),classes=support,reserve=reserve_support,mixture_prior_exact=str(fraction),fitting_records_sha256=qualified.old.base.digest(fitting),reserve_records_sha256=qualified.old.base.digest(reserve),stock_sha256=qualified.old.base.digest(sorted(stock)),vocabulary=vocabulary,returns=returns)
    budget();return fit,definition

def cell_panel(rows,fits,audit,budget,checkpoint):
    book={}
    for g in sorted({r['group'] for r in rows}):
        records=[r for r in rows if r['group']==g];f=records[0]['fold'];assert all(r['fold']==f for r in records)
        words,denominators,queries=qualified.forecast(records,fits[f],audit,budget)
        counted=qualified.old.pairs.pair_counts([r['text'] for r in records],fits[f]['stock'],audit)
        observed=[sum(w['observed'][k] for w in words) for k in range(4)]
        assert observed[0]==counted['near_pairs'] and denominators[0]==counted['all_pairs']
        book[g]=dict(records=len(records),words=len(words),observed=observed,expected=[[fsum(w['expected'][m][k] for w in words) for k in range(4)] for m in range(4)],denominators=denominators,same_width_pairs=counted['same_width_pairs'])
        checkpoint(dict(group=g,words=len(words),queries=queries))
    return book

def assess(panels,audit=False):
    assessments={}
    for key,book in panels.items():
        support=dict(groups=len(book),records=sum(r['records'] for r in book.values()),observed_near_pairs=sum(r['observed'][0] for r in book.values()),same_width_groups=sum(r['same_width_pairs']>0 for r in book.values()))
        support['passes']=support['groups']>=20 and support['records']>=200 and support['observed_near_pairs']>=50 and support['same_width_groups']>=20
        tests={}
        for mi,m in enumerate(qualified.MODELS):
            tests[m]={}
            for ki,metric in enumerate(qualified.METRICS):
                values={g:(r['observed'][ki]-r['expected'][mi][ki])/r['denominators'][ki] if r['denominators'][ki] else 0. for g,r in book.items()}
                seed=2240000 if mi==0 and ki==0 else 2240100+10*ki+mi
                tests[m][metric]=qualified.old.base.estimate(values,seed,qualified.MARGINS[ki],audit) if support['passes'] else dict(status='UNASSESSABLE')
        t=tests['WORD_RESET']['NEAR']
        assessments[key]=dict(support=support,tests=tests,stronger_lower_beyond_margin=t['status']=='POSITIVE' and t['range'][0]>.002+1e-9)
    return assessments

def verdict(assessments):
    if len(assessments)!=4 or not all(x['support']['passes'] for x in assessments.values()):return 'UNASSESSABLE_COMMON_CROSSED_PREFIX_NEAR'
    statuses=[x['tests']['WORD_RESET']['NEAR']['status'] for x in assessments.values()]
    for status,result in [('POSITIVE','COMMON_CROSSED_PREFIX_NEAR_SHORTFALL'),('NEGATIVE','COMMON_CROSSED_PREFIX_NEAR_OVERPREDICTION'),('EQUIVALENT','COMMON_CROSSED_PREFIX_NEAR_WITHIN_MARGIN')]:
        if all(x==status for x in statuses):return result
    return 'OPEN_OR_MIXED_COMMON_CROSSED_PREFIX_NEAR'

def evaluate(frame_archive,packet,split,folds,owned,audit,budget,checkpoint,seal):
    from tools import common_near_calibration as calibration
    from tools.all_fit_near_study import state_snapshot
    assert frame_archive['source_role']=='DERIVED_TRAIN_PROFILE_POLICY_CAPACITY' and frame_archive['protected_access'] is False
    assert frame_archive['raw_frames_preserved'] and not frame_archive['new_generation']
    assert frame_archive['forecasts_inherited_from_qualified_source'] and not frame_archive['original_component_forecasts_recomputed']
    original={v:x['frames'] for v,x in frame_archive['views'].items()}
    frames,oldfits=qualified.cells.rebuild(qualified.parent(original),packet,split,folds,owned,audit,budget)
    # Original roles/digests/ten full fits replay before new common refitting.
    del oldfits
    matched,disposition=match_locations(frames,split,folds,audit);groups=sorted({r['group'] for r in matched[VIEWS[0]]})
    assert groups==sorted({r['group'] for r in matched[VIEWS[1]]})
    if not owned:
        assert len(matched[VIEWS[0]])==len(matched[VIEWS[1]])==679 and len(groups)==43
        assert [sum(len(r['text'].split(' ')) for r in matched[v]) for v in VIEWS]==[4968,5023]
        assert [len(frames[v])-len(matched[v]) for v in VIEWS]==[3,896]
    labels,commonlabels=consensus_classes(packet,groups);fits={};definitions={};alphabet=tuple(packet['original_models']['alphabet'])
    for v in VIEWS:
        fits[v]={};definitions[v]={}
        for f in range(5):
            weights=packet['original_models']['views'][v][str(f)]['substitution_weights']
            fit,d=common_fit(matched[v],commonlabels,f,alphabet,weights,audit,calibration.reserve_offset,calibration.reserve_fit,budget)
            definitions[v][str(f)]=d
            if fit is None:raise ValueError('FROZEN_COMMON_FIT_OR_CALIBRATION_SUPPORT:'+v+'/'+str(f)+'/'+d['status'])
            fits[v][f]=fit;checkpoint(dict(stage='COMMON_FIT_READY',view=v,fold=f))
    for f in range(5):
        a,b=(definitions[v][str(f)] for v in VIEWS)
        for key in ('fitting_groups','reserve_groups','query_groups','mixture_prior_exact'):assert a[key]==b[key]
        for z in ('A','B'):assert a['classes'][z]['groups']==b['classes'][z]['groups']
    before=qualified.old.base.digest(state_snapshot(fits))
    seal(dict(role='FROZEN_COMMON_TRAIN_MODEL_DEFINITION',new_parameters_follow_unchanged_estimators=True,protected_data_in_model_definitions=False,models=state_snapshot(fits),definitions=definitions,common_labels=commonlabels,source_labels=labels,original_full_TRAIN_frames=frames,matching_disposition=disposition,globals_sealed_before_any_query_forecast=True))
    panels={}
    for fitview in VIEWS:
        for obsview in VIEWS:
            key=fitview+'__'+obsview
            panels[key]=cell_panel(matched[obsview],fits[fitview],audit,budget,lambda row:checkpoint(dict(row,stage='CROSSED_QUERY_GROUP_COMPLETE',cell=key)))
    assert qualified.old.base.digest(state_snapshot(fits))==before
    for obs in VIEWS:
        a,b=(panels[v+'__'+obs] for v in VIEWS)
        assert {g:[r['observed'][:3],r['denominators'],r['records'],r['words'],r['same_width_pairs']] for g,r in a.items()}=={g:[r['observed'][:3],r['denominators'],r['records'],r['words'],r['same_width_pairs']] for g,r in b.items()}
    assessment=assess(panels,audit)
    return dict(source_role='DERIVED_TRAIN_COMMON_CROSSED_PREFIX_NEAR',protected_access=False,original_MS_first_words_omitted=True,raw_frames_preserved=True,original_frames=frames,matching_disposition=disposition,matched_record_digests={v:qualified.old.base.digest(rs) for v,rs in matched.items()},common_groups=groups,common_labels=commonlabels,source_labels=labels,fit_definitions=definitions,panels=panels,assessment=assessment,outcome=verdict(assessment),all_four_stronger_lower_beyond_margin=all(x['stronger_lower_beyond_margin'] for x in assessment.values()),global_parameters_unchanged_after_query=True,phase_local_global_parameter_fingerprint_verified=True,new_generations=0,full_original_models_reconstructed_before_refitting=True,query_word_score_ledger_emitted=False,original_probability_integration_recomputed=True,substitution_weights_inert_constructor_bookkeeping_only=True)
