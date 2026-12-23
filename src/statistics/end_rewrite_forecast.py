"""Deterministic end-emission forecasts with input-only neighbor context."""
from collections import defaultdict,Counter

MODELS=('ID','END_GLOBAL','END_CONTEXT')
def decompose(source,target,max_emission=3):
    if len(source)<3:return dict(status='SHORT_INPUT',candidates=[])
    core=source[1:-1];candidates=[]
    for i in range(len(target)-len(core)+1):
        if target.startswith(core,i) and i<=max_emission and len(target)-i-len(core)<=max_emission:
            candidates.append(dict(prefix=target[:i],suffix=target[i+len(core):],core_start=i))
    return dict(status='UNIQUE' if len(candidates)==1 else 'NO_DECOMPOSITION' if not candidates else 'AMBIGUOUS_DECOMPOSITION',candidates=candidates)

def features(pairs):
    blocks=defaultdict(list)
    for p in pairs:
        if p['role']!='PRIOR_TRAIN':raise ValueError('Protected source')
        blocks[p['case'],p['block_ordinal']].append(p)
    table=[]
    for key,pp in blocks.items():
        pp.sort(key=lambda p:p['surface_index'])
        if [p['surface_index'] for p in pp]!=list(range(len(pp))):raise ValueError('Broken source block order')
        for i,p in enumerate(pp):
            if p['status']!='COMPLETE_UNFLAGGED':continue
            text=''.join(p['child_unsandhied_values']);contexts={};cues={}
            for side,offset in [('PREFIX',-1),('SUFFIX',1)]:
                j=i+offset;neighbor=pp[j] if 0<=j<len(pp) else None
                if p['source_layer_agreement']!='EXACT_SOURCE_LAYER_AGREEMENT':value='UNKNOWN';reason='BLOCK_LAYER_DIFFERENCE'
                elif neighbor is None:value='START' if side=='PREFIX' else 'END';reason='BLOCK_EDGE'
                elif neighbor['status']!='COMPLETE_UNFLAGGED':value='UNKNOWN';reason='NEIGHBOR_NOT_COMPLETE_UNFLAGGED'
                else:
                    u=''.join(neighbor['child_unsandhied_values']);assert u;value='CHAR:'+(u[-1] if side=='PREFIX' else u[0]);reason='SUPPLIED_UNFLAGGED_INPUT_EDGE'
                contexts[side]=value;cues[side]=dict(neighbor_pair_id=neighbor['pair_id'] if neighbor else None,value=value,reason=reason)
            table.append(dict(pair_id=p['pair_id'],case=p['case'],block_ordinal=p['block_ordinal'],group_id=p['group_id'],role='PRIOR_TRAIN',input_components=p['child_unsandhied_values'],input=text,target=p['parent_FORM'],changed=text!=p['parent_FORM'],prefix_context=contexts['PREFIX'],suffix_context=contexts['SUFFIX'],context_cues=cues,source_layer_agreement=p['source_layer_agreement']))
    return table

def fit(training,held_group,max_emission=3):
    if any(r['role']!='PRIOR_TRAIN' or r['group_id']==held_group for r in training):raise ValueError('Protected or forecast group leaked into fit')
    global_cells=defaultdict(lambda:defaultdict(list));context_cells=defaultdict(lambda:defaultdict(list));dispositions=[]
    for r in training:
        decomposition=decompose(r['input'],r['target'],max_emission);dispositions.append(dict(pair_id=r['pair_id'],**decomposition))
        if decomposition['status']!='UNIQUE':continue
        choice=decomposition['candidates'][0]
        for side,edge,context,emission in [('PREFIX',r['input'][0],r['prefix_context'],choice['prefix']),('SUFFIX',r['input'][-1],r['suffix_context'],choice['suffix'])]:
            global_cells[side,edge][emission].append(r['pair_id']);context_cells[side,edge,context][emission].append(r['pair_id'])
    def serialize(cells):return [dict(key=list(key),emissions=[dict(output=value,count=len(ids),pair_ids=ids) for value,ids in sorted(outputs.items())]) for key,outputs in sorted(cells.items())]
    return dict(held_group=held_group,training_pair_ids=[r['pair_id'] for r in training],training_groups=sorted({r['group_id'] for r in training}),training_input_strings=sorted({r['input'] for r in training}),dispositions=dispositions,global_cells=serialize(global_cells),context_cells=serialize(context_cells),max_emission=max_emission)

def choose(emissions,identity):
    highest=max(e['count'] for e in emissions);tied=[e['output'] for e in emissions if e['count']==highest]
    return identity if identity in tied else min(tied,key=lambda s:(len(s),s))

def predict(input_text,prefix_context,suffix_context,fitted,model,minimum_context=2):
    # Deliberately accepts NO target or full source-row object.
    if model not in MODELS:raise ValueError('Unknown predictor')
    if not input_text:raise ValueError('Nonempty supplied input required')
    if model=='ID':return dict(output=input_text,reason='IDENTITY_BASELINE',edge_choices=[])
    if len(input_text)<3:return dict(output=input_text,reason='SHORT_INPUT',edge_choices=[])
    gc={tuple(c['key']):c['emissions'] for c in fitted['global_cells']};cc={tuple(c['key']):c['emissions'] for c in fitted['context_cells']};traces=[]
    for side,edge,context in [('PREFIX',input_text[0],prefix_context),('SUFFIX',input_text[-1],suffix_context)]:
        gkey=(side,edge);ckey=(side,edge,context);emissions=cc.get(ckey,[]);total=sum(e['count'] for e in emissions)
        if model=='END_CONTEXT' and total>=minimum_context:tier='CONTEXT';selected=emissions;output=choose(selected,edge)
        elif gc.get(gkey):tier='GLOBAL';selected=gc[gkey];output=choose(selected,edge)
        else:tier='IDENTITY_FALLBACK';selected=[];output=edge
        traces.append(dict(side=side,input_edge=edge,neighbor_context=context,context_occurrences=total,used_tier=tier,emissions=selected,chosen_output=output))
    return dict(output=traces[0]['chosen_output']+input_text[1:-1]+traces[1]['chosen_output'],reason='EDGE_EMISSIONS',edge_choices=traces)

def summarize(predictions):
    def metrics(rows):
        return dict(targets=len(rows),correct=sum(r['correct'] for r in rows),changed_targets=sum(r['changed_target'] for r in rows),changed_correct=sum(r['changed_target'] and r['correct'] for r in rows),unchanged_targets=sum(not r['changed_target'] for r in rows),unchanged_correct=sum(not r['changed_target'] and r['correct'] for r in rows),unseen_inputs=sum(not r['input_seen_in_training'] for r in rows),unseen_correct=sum(not r['input_seen_in_training'] and r['correct'] for r in rows),unseen_changed_correct=sum(not r['input_seen_in_training'] and r['changed_target'] and r['correct'] for r in rows),correct_rewrites=sum(r['rewritten'] and r['correct'] for r in rows),wrong_rewrites=sum(r['rewritten'] and not r['correct'] for r in rows),improvements_over_ID=sum(r['correct'] and r['changed_target'] for r in rows),losses_vs_ID=sum(not r['correct'] and not r['changed_target'] for r in rows),fallback_reasons=dict(sorted(Counter(r['prediction']['reason'] for r in rows).items())),edge_tiers=dict(sorted(Counter(e['used_tier'] for r in rows for e in r['prediction']['edge_choices']).items())))
    overall={m:metrics([r for r in predictions if r['model']==m]) for m in MODELS}
    groups=sorted({r['held_group'] for r in predictions});bygroup={g:{m:metrics([r for r in predictions if r['model']==m and r['held_group']==g]) for m in MODELS} for g in groups}
    strata={}
    for m in MODELS:
        strata[m]={}
        for changed in (False,True):
            for seen in (False,True):
                rr=[r for r in predictions if r['model']==m and r['changed_target']==changed and r['input_seen_in_training']==seen]
                strata[m][('CHANGED' if changed else 'UNCHANGED')+'_'+('SEEN' if seen else 'UNSEEN')]=metrics(rr)
    P1=overall['END_CONTEXT']['correct']>overall['ID']['correct'];P2=overall['END_CONTEXT']['unseen_changed_correct']>0
    return dict(overall=overall,by_held_group=bygroup,strata=strata,P1_context_beats_identity=P1,P2_unseen_changed_correct=P2,forecast_gate=P1 and P2,adaptive_external_TRAIN=True,oracle_input_words_and_contexts=True,no_native_or_language_claim=True)
