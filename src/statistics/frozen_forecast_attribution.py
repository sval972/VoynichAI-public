"""Reference-aware support accounting over frozen forecasts; never a predictor."""
from collections import Counter

def decompositions(source,target):
    if len(source)<3:return []
    core=source[1:-1];result=[]
    for i in range(min(3,len(target))+1):
        j=i+len(core)
        if target[i:j]==core and 0<=len(target)-j<=3:result.append(dict(prefix=target[:i],suffix=target[j:],core_start=i))
    return result

def diagnose(feature,prediction,fitted):
    source=feature['input'];target=feature['target'];model=prediction['model'];short=len(source)<3
    dc=decompositions(source,target);sides={}
    gc={tuple(c['key']):c['emissions'] for c in fitted['global_cells']};cc={tuple(c['key']):c['emissions'] for c in fitted['context_cells']}
    for side,edge,context in [('PREFIX',source[0],feature['prefix_context']),('SUFFIX',source[-1],feature['suffix_context'])]:
        global_e=gc.get((side,edge),[]);context_e=cc.get((side,edge,context),[]);n=sum(e['count'] for e in context_e)
        global_support={e['output'] for e in global_e} if global_e else {edge};raw_context={e['output'] for e in context_e}
        if model=='END_CONTEXT' and n>=2:selected=raw_context;tier='CONTEXT'
        elif global_e:selected=global_support;tier='GLOBAL'
        else:selected={edge};tier='IDENTITY_FALLBACK'
        sides[side]=dict(global_support=sorted(global_support),raw_context_support=sorted(raw_context),selected_support=sorted(selected),context_occurrences=n,selected_tier=tier)
    def supports(kind):
        return any(d['prefix'] in sides['PREFIX'][kind] and d['suffix'] in sides['SUFFIX'][kind] for d in dc)
    if model=='ID' or short:selected=global_support=(source==target);raw_context=False
    else:selected=supports('selected_support');global_support=supports('global_support');raw_context=supports('raw_context_support')
    correct=prediction['prediction']['output']==target
    if correct:bucket='CORRECT_FROZEN_OUTPUT'
    elif model=='ID':bucket='ID_POLICY_MISS'
    elif short:bucket='SHORT_INPUT_POLICY_MISS'
    elif not dc:bucket='NO_CORE_DECOMPOSITION'
    elif not selected:bucket='MISSING_SELECTED_EMISSION_SUPPORT'
    else:bucket='AVAILABLE_BUT_NOT_CHOSEN'
    required=[]
    for d in dc:
        row=dict(**d)
        for side,key in [('PREFIX','prefix'),('SUFFIX','suffix')]:
            row[side]={kind:d[key] in sides[side][kind] for kind in ('global_support','raw_context_support','selected_support')}
        required.append(row)
    # The frozen output itself must be allowed by its operational support.
    if model=='ID' or short:assert prediction['prediction']['output']==source
    else:
        out=prediction['prediction']['output'];assert any(d['prefix'] in sides['PREFIX']['selected_support'] and d['suffix'] in sides['SUFFIX']['selected_support'] for d in decompositions(source,out))
    return dict(pair_id=feature['pair_id'],held_group=prediction['held_group'],model=model,input=source,target=target,frozen_output=prediction['prediction']['output'],correct=correct,changed_target=feature['changed'],input_seen_in_training=prediction['input_seen_in_training'],bucket=bucket,short_input=short,target_decomposition_count=len(dc),target_decomposition_ambiguous=len(dc)>1,required_emissions=required,edge_supports=sides,target_in_global_support=global_support,target_in_selected_support=selected,target_in_raw_context_support=raw_context,sparse_context_target_available=bool(model=='END_CONTEXT' and raw_context and any(s['context_occurrences']<2 for s in sides.values())),target_support_lost_by_context=bool(model=='END_CONTEXT' and global_support and not selected),oracle_support_is_not_a_forecast=True)

def summarize(rows):
    def counts(rr):
        return dict(targets=len(rr),correct=sum(r['correct'] for r in rr),buckets=dict(sorted(Counter(r['bucket'] for r in rr).items())),short_inputs=sum(r['short_input'] for r in rr),ambiguous_target_decompositions=sum(r['target_decomposition_ambiguous'] for r in rr),oracle_selected_support=sum(r['target_in_selected_support'] for r in rr),oracle_global_support=sum(r['target_in_global_support'] for r in rr),raw_context_support=sum(r['target_in_raw_context_support'] for r in rr),sparse_context_target_available=sum(r['sparse_context_target_available'] for r in rr),support_lost_by_context=sum(r['target_support_lost_by_context'] for r in rr))
    models=('ID','END_GLOBAL','END_CONTEXT');overall={m:counts([r for r in rows if r['model']==m]) for m in models};strata={}
    for m in models:
        strata[m]={}
        for changed in (False,True):
            for seen in (False,True):strata[m][('CHANGED' if changed else 'UNCHANGED')+'_'+('SEEN' if seen else 'UNSEEN')]=counts([r for r in rows if r['model']==m and r['changed_target']==changed and r['input_seen_in_training']==seen])
    changed_context=[r for r in rows if r['model']=='END_CONTEXT' and r['changed_target'] and not r['correct']]
    return dict(overall=overall,changed={m:counts([r for r in rows if r['model']==m and r['changed_target']]) for m in models},unchanged={m:counts([r for r in rows if r['model']==m and not r['changed_target']]) for m in models},strata=strata,by_held_group={g:{m:counts([r for r in rows if r['held_group']==g and r['model']==m]) for m in models} for g in sorted({r['held_group'] for r in rows})},all_changed_context_errors_missing_selected_support=bool(changed_context) and all(r['bucket']=='MISSING_SELECTED_EMISSION_SUPPORT' for r in changed_context),no_refit_or_changed_forecast=True,reference_aware_support_not_achieved_accuracy=True)
