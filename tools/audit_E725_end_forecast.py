from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,gzip,json,time,inspect
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
start=time.perf_counter();out=Path('results/E725/v1');reg=load('data/metadata/E725_preregistration.json')
for n in ('preregistration','code_freeze','features_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E725_'+n+'.json')['bindings'])
with gzip.open('results/E723/v1/outer_token_pairs.jsonl.gz','rt',encoding='utf8') as f:pairs=[json.loads(x) for x in f]
table=load(out/'feature_target_table.json');expected=[]
for p in pairs:
    if p['status']!='COMPLETE_UNFLAGGED':continue
    block=[q for q in pairs if q['case']==p['case'] and q['block_ordinal']==p['block_ordinal']];block.sort(key=lambda q:q['surface_index']);i=block.index(p);contexts={};cues={}
    for side,step in [('PREFIX',-1),('SUFFIX',1)]:
        j=i+step;other=block[j] if 0<=j<len(block) else None
        if p['source_layer_agreement']!='EXACT_SOURCE_LAYER_AGREEMENT':value='UNKNOWN';reason='BLOCK_LAYER_DIFFERENCE'
        elif other is None:value='START' if side=='PREFIX' else 'END';reason='BLOCK_EDGE'
        elif other['status']!='COMPLETE_UNFLAGGED':value='UNKNOWN';reason='NEIGHBOR_NOT_COMPLETE_UNFLAGGED'
        else:
            text=''.join(other['child_unsandhied_values']);value='CHAR:'+(text[-1] if side=='PREFIX' else text[0]);reason='SUPPLIED_UNFLAGGED_INPUT_EDGE'
        contexts[side]=value;cues[side]=dict(neighbor_pair_id=other['pair_id'] if other else None,value=value,reason=reason)
    text=''.join(p['child_unsandhied_values'])
    expected.append(dict(pair_id=p['pair_id'],case=p['case'],block_ordinal=p['block_ordinal'],group_id=p['group_id'],role='PRIOR_TRAIN',input_components=p['child_unsandhied_values'],input=text,target=p['parent_FORM'],changed=text!=p['parent_FORM'],prefix_context=contexts['PREFIX'],suffix_context=contexts['SUFFIX'],context_cues=cues,source_layer_agreement=p['source_layer_agreement']))
assert table==expected and len(table)==356
def decomposition(source,target):
    if len(source)<3:return dict(status='SHORT_INPUT',candidates=[])
    core=source[1:-1];found=[]
    for prefix_length in range(4):
        for suffix_length in range(4):
            if prefix_length+len(core)+suffix_length==len(target) and target[prefix_length:prefix_length+len(core)]==core:
                found.append(dict(prefix=target[:prefix_length],suffix=target[prefix_length+len(core):],core_start=prefix_length))
    found.sort(key=lambda x:x['core_start']);return dict(status='UNIQUE' if len(found)==1 else 'NO_DECOMPOSITION' if len(found)==0 else 'AMBIGUOUS_DECOMPOSITION',candidates=found)
def fitting(training,held):
    events=[];dispositions=[]
    for r in training:
        assert r['group_id']!=held and r['role']=='PRIOR_TRAIN';d=decomposition(r['input'],r['target']);dispositions.append(dict(pair_id=r['pair_id'],**d))
        if d['status']!='UNIQUE':continue
        for side,edge,context,output in [('PREFIX',r['input'][0],r['prefix_context'],d['candidates'][0]['prefix']),('SUFFIX',r['input'][-1],r['suffix_context'],d['candidates'][0]['suffix'])]:events.append((side,edge,context,output,r['pair_id']))
    def cells(contextual):
        keys=sorted({e[:3] if contextual else e[:2] for e in events});result=[]
        for key in keys:
            ee=[e for e in events if (e[:3] if contextual else e[:2])==key];outputs=sorted({e[3] for e in ee})
            result.append(dict(key=list(key),emissions=[dict(output=o,count=sum(e[3]==o for e in ee),pair_ids=[e[4] for e in ee if e[3]==o]) for o in outputs]))
        return result
    return dict(held_group=held,training_pair_ids=[r['pair_id'] for r in training],training_groups=sorted({r['group_id'] for r in training}),training_input_strings=sorted({r['input'] for r in training}),dispositions=dispositions,global_cells=cells(False),context_cells=cells(True),max_emission=3)
def winner(emissions,identity):
    peak=max(e['count'] for e in emissions);choices=[e['output'] for e in emissions if e['count']==peak]
    return sorted(choices,key=lambda x:(x!=identity,len(x),x))[0]
def forecast(text,pc,sc,model,fitted):
    if model=='ID':return dict(output=text,reason='IDENTITY_BASELINE',edge_choices=[])
    if len(text)<3:return dict(output=text,reason='SHORT_INPUT',edge_choices=[])
    traces=[]
    for side,edge,context in [('PREFIX',text[0],pc),('SUFFIX',text[-1],sc)]:
        global_cell=next((c['emissions'] for c in fitted['global_cells'] if c['key']==[side,edge]),[])
        context_cell=next((c['emissions'] for c in fitted['context_cells'] if c['key']==[side,edge,context]),[]);total=sum(e['count'] for e in context_cell)
        if model=='END_CONTEXT' and total>=2:chosen=context_cell;tier='CONTEXT'
        elif global_cell:chosen=global_cell;tier='GLOBAL'
        else:chosen=[];tier='IDENTITY_FALLBACK'
        output=winner(chosen,edge) if chosen else edge
        traces.append(dict(side=side,input_edge=edge,neighbor_context=context,context_occurrences=total,used_tier=tier,emissions=chosen,chosen_output=output))
    return dict(output=traces[0]['chosen_output']+text[1:-1]+traces[1]['chosen_output'],reason='EDGE_EMISSIONS',edge_choices=traces)
folds=load(out/'folds.json');groups=sorted({r['group_id'] for r in table});assert [f['held_group'] for f in folds]==groups and len(groups)==6
predictions=[];fit_events=0
for fold in folds:
    held=fold['held_group'];training=[r for r in table if r['group_id']!=held];testing=[r for r in table if r['group_id']==held]
    assert fold['training_targets']==len(training) and fold['forecast_targets']==len(testing)
    fitted=fitting(training,held);assert fitted==load(fold['fit_path']);assert held not in fitted['training_groups']
    fit_events+=sum(e['count'] for c in fitted['global_cells'] for e in c['emissions'])
    for r in testing:
        for model in ('ID','END_GLOBAL','END_CONTEXT'):
            pred=forecast(r['input'],r['prefix_context'],r['suffix_context'],model,fitted)
            predictions.append(dict(pair_id=r['pair_id'],held_group=held,model=model,input=r['input'],target=r['target'],input_seen_in_training=r['input'] in fitted['training_input_strings'],changed_target=r['changed'],prediction=pred,correct=pred['output']==r['target'],rewritten=pred['output']!=r['input']))
with gzip.open(out/'predictions.jsonl.gz','rt',encoding='utf8') as f:assert predictions==[json.loads(x) for x in f]
assert len(predictions)==1068
def metric(rows):
    return dict(targets=len(rows),correct=sum(r['correct'] for r in rows),changed_targets=sum(r['changed_target'] for r in rows),changed_correct=sum(r['changed_target'] and r['correct'] for r in rows),unchanged_targets=sum(not r['changed_target'] for r in rows),unchanged_correct=sum(not r['changed_target'] and r['correct'] for r in rows),unseen_inputs=sum(not r['input_seen_in_training'] for r in rows),unseen_correct=sum(not r['input_seen_in_training'] and r['correct'] for r in rows),unseen_changed_correct=sum(not r['input_seen_in_training'] and r['changed_target'] and r['correct'] for r in rows),correct_rewrites=sum(r['rewritten'] and r['correct'] for r in rows),wrong_rewrites=sum(r['rewritten'] and not r['correct'] for r in rows),improvements_over_ID=sum(r['correct'] and r['changed_target'] for r in rows),losses_vs_ID=sum(not r['correct'] and not r['changed_target'] for r in rows),fallback_reasons=dict(Counter(r['prediction']['reason'] for r in rows)),edge_tiers=dict(Counter(e['used_tier'] for r in rows for e in r['prediction']['edge_choices'])))
s=load(out/'summary.json')
for model in ('ID','END_GLOBAL','END_CONTEXT'):
    rr=[r for r in predictions if r['model']==model];assert s['overall'][model]==metric(rr)
    for group in groups:assert s['by_held_group'][group][model]==metric([r for r in rr if r['held_group']==group])
    for changed in (False,True):
        for seen in (False,True):
            key=('CHANGED' if changed else 'UNCHANGED')+'_'+('SEEN' if seen else 'UNSEEN');assert s['strata'][model][key]==metric([r for r in rr if r['changed_target']==changed and r['input_seen_in_training']==seen])
assert [s['overall'][m]['correct'] for m in ('ID','END_GLOBAL','END_CONTEXT')]==[324,324,320]
assert all(s['overall'][m]['changed_correct']==0 for m in ('ID','END_GLOBAL','END_CONTEXT'))
assert not s['P1_context_beats_identity'] and not s['P2_unseen_changed_correct'] and not s['forecast_gate']
assert load(out/'feature_receipt.json')['fixtures']==18 and load(out/'run_receipt.json')['forecasts']==1068
assert datetime.fromisoformat(load('data/metadata/E725_features_freeze.json')['utc'])<datetime.fromisoformat(load(out/'run_receipt.json')['utc'])
assert time.perf_counter()-start<reg['phase_seconds']
dump(out/'independent_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=18,targets=356,changed_targets=32,groups=6,forecasts=1068,training_edge_events_checked=fit_events,correct={'ID':324,'END_GLOBAL':324,'END_CONTEXT':320},changed_correct=0,context_wrong_rewrites=5,context_losses_vs_identity=4,P1=False,P2=False,all_contexts_decompositions_counts_group_exclusions_predictions_and_metrics_replayed=True,supplied_quality_metadata_is_oracle=True,seconds=time.perf_counter()-start,limits='Independent source/feature/fit/forecast replay. Input neighbor characters come only from U annotations, but context availability uses predeclared provider/source-layer QA metadata, partly derived from written/comment layers. Supplied words, flags and quality metadata are oracle inputs; not target-free unknown-text decoding, untouched validation or linguistic truth.'))
print(load(out/'independent_audit.json'))
