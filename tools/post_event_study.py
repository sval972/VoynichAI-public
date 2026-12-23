"""Whole-word matched-information production comparison; no source I/O."""
from math import fsum
import time
from tools import post_event_identity as model,post_event_assessment as assessment
from tools import common_near_study as common
from tools.gate_oracle_core import restore_fit
from tools.all_fit_near_study import state_snapshot
VIEWS=common.VIEWS

def validate_geometry(frames,matched,owned):
    assert sum(map(len,frames.values()))==2257
    assert sum(len(r['text'].split(' ')) for rs in frames.values() for r in rs)==17676
    assert all(r['group'].startswith('OWN') is owned for rs in frames.values() for r in rs)
    assert [len(matched[v]) for v in VIEWS]==([682,682] if owned else [679,679])
    assert [sum(len(r['text'].split(' ')) for r in matched[v]) for v in VIEWS]==([5000,5537] if owned else [4968,5023])

def evaluate(archive,packet,split,folds,owned,audit,budget,checkpoint,seal,generated):
    assert archive['source_role']=='DERIVED_TRAIN_GATE_ORACLE_NEAR' and archive['protected_access'] is False
    assert archive['global_parameters_unchanged_after_query'] and archive['raw_frames_preserved'] and archive['new_generations']==0
    assert packet['role']=='FROZEN_COMMON_TRAIN_MODEL_DEFINITION' and packet['globals_sealed_before_any_query_forecast'] and not packet['protected_data_in_model_definitions']
    frames=archive['original_frames'];matched,disposition=common.match_locations(frames,split,folds,audit)
    assert frames==packet['original_full_TRAIN_frames'] and disposition==archive['matching_disposition']==packet['matching_disposition']
    assert {v:model.old.base.digest(rs) for v,rs in matched.items()}==archive['matched_record_digests']
    assert len({r['group'] for r in matched[VIEWS[0]]})==43;validate_geometry(frames,matched,owned)
    assert set(packet['models'])==set(VIEWS)
    for v in VIEWS:
        assert set(packet['models'][v])==set(map(str,range(5)))
        for f in range(5):
            d=packet['definitions'][v][str(f)]
            for name,fs in [('fitting_groups',set(range(5))-{f,(f+1)%5}),('reserve_groups',{(f+1)%5}),('query_groups',{f})]:
                assert d[name]==sorted({r['group'] for r in matched[v] if r['fold'] in fs})
    fits={v:{int(f):restore_fit(d,audit) for f,d in ds.items()} for v,ds in packet['models'].items()}
    assert state_snapshot(fits)==packet['models'];before=model.old.base.digest(state_snapshot(fits))
    learned={v:{} for v in VIEWS}
    for v in VIEWS:
        for f,fit in fits[v].items():
            reserve=[r for r in matched[v] if r['fold']==(f+1)%5]
            learned[v][str(f)]=model.reserve_fit(reserve,fit,audit,budget)
            assert learned[v][str(f)]['status']=='FINITE_12_UPDATE_MAP','Reserve support failure'
            checkpoint(dict(stage='RESERVE_IDENTITY_WEIGHTS_COMPLETE',fitview=v,fold=f))
    assert model.old.base.digest(state_snapshot(fits))==before
    sealed=dict(packet,post_event_identity_fits=learned,post_event_new_free_scalars=20,post_event_weights_sealed_before_queries=True)
    seal(sealed);panels={};maximum=0.;early=False;drawn=0
    total=19*3*2*sum(len(r['text'].split(' ')) for rs in matched.values() for r in rs)
    for fi,fv in enumerate(VIEWS):
        for oi,ov in enumerate(VIEWS):
            key=fv+'__'+ov;book={}
            for gi,g in enumerate(sorted({r['group'] for r in matched[ov]})):
                rs=[r for r in matched[ov] if r['group']==g];f=folds[g];fit=fits[fv][f];weights=learned[fv][str(f)]['weights']
                ledger,delta=model.forecast(rs,fit,weights,audit,budget);maximum=max(maximum,delta)
                observed=assessment.moments(rs,[r['text'] for r in rs],fit['stock'],audit)
                supplied=[dict(page=r['page'],locus=r['locus'],widths=list(map(len,r['text'].split(' ')))) for r in rs]
                row=dict(records=len(rs),words=ledger,observed=observed,generation={})
                for mi,m in enumerate(model.MODELS):
                    cohorts=[];start=time.perf_counter();nwords=len(ledger)*19
                    for draw in range(19):
                        seed=224100000+1000000*fi+100000*oi+10000*mi+100*gi+draw
                        output=model.draw(supplied,fit,weights,m,seed,audit,budget)
                        assert len(output['texts'])==len(rs)
                        counted=assessment.moments(rs,output['texts'],fit['stock'],audit)
                        identity=dict(cell=key,group=g,model=m,draw=draw,**output)
                        h=generated(identity);cohorts.append(dict(moments=counted,seed=seed,generated_record_sha256=h,operation_counts=output['operation_counts']))
                        drawn+=len(ledger)
                    row['generation'][m]=cohorts
                    checkpoint(dict(stage='GENERATION_MODEL_GROUP_COMPLETE',cell=key,group=g,model=m,cohorts=19,words=nwords,total_words_drawn=drawn,total_words_planned=total))
                    if not early:
                        elapsed=time.perf_counter()-start
                        checkpoint(dict(stage='EARLY_COST_PROJECTION',batch_seconds=elapsed,batch_words=nwords,remaining_words=total-drawn,projected_remaining_seconds=elapsed/nwords*(total-drawn)))
                        early=True
                book[g]=row
            panels[key]=book
    assert drawn==total and model.old.base.digest(state_snapshot(fits))==before
    evaluated={key:assessment.assess(book,audit) for key,book in panels.items()}
    return dict(source_role='DERIVED_TRAIN_POST_EVENT_IDENTITY',protected_access=False,raw_frames_preserved=True,original_frames=frames,matching_disposition=disposition,matched_record_digests=archive['matched_record_digests'],common_groups=archive['common_groups'],panels=panels,assessment=evaluated,outcome=assessment.verdict(evaluated),global_parameters_unchanged_after_query=True,original_model_parameters_changed=0,new_free_scalars=20,new_generation_words=drawn,generation_cohorts=19,models=list(model.MODELS),maximum_fresh_formula_delta=maximum,supplied_to_generation=['page','locus','every_word_width','word_count','record_layout'],true_query_category_given=False,original_MS_first_words_omitted=True,reserve_fits=learned)
