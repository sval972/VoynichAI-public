from pathlib import Path
import gzip,json,time,collections,sys
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
OUT=Path('results/E623/v1')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]
def inputs():return {m['model_id']:m for m in load('results/E622/v1/NATIVE/models.json')},read('results/E622/v1/NATIVE/questions.jsonl.gz')
def preflight():
    p=load('data/metadata/E623_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E623_input_freeze.json')['bindings']);check_guard('E623_BLIND_UNION_PREPARATION');return p
def custom():
    from src.statistics.lazy_inverse_option_decision import decide_options
    from src.statistics.positive_option_capacity_adapter import transport_options
    p=preflight();out=OUT/'CUSTOM';out.mkdir(exist_ok=False);(out/'decisions').mkdir();models,questions=inputs();qs={q['question_id']:q for q in questions};cases={c['question_id']:c for c in read(OUT/'prepared_cases.jsonl.gz')};classes=load(OUT/'ordinary_classes.json');start=time.monotonic();paths=[];counts=collections.Counter();halt=None
    for i,(signature,g) in enumerate(classes.items()):
        remaining=p['phase_seconds']-(time.monotonic()-start)
        if remaining<=0 or Path(p['stop_marker']).exists():break
        source=g['representative_question_id'];q=qs[source];c=cases[source];s=models[q['model_id']]['spec'];aux=dict(s,atom_alphabet=c['auxiliary_alphabet'])
        if c['auxiliary_domain']<=4096:r=decide_options(**aux,queries=[],max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=min(p['custom_seconds'],remaining))
        else:r=dict(status='UNSUPPORTED_SCOPE',witness=None,negative_certificate=None,stop_reason='AUXILIARY_DOMAIN_EXCEEDS_4096')
        cert=transport_options(r['witness'],aux,s,[]) if r['status']=='POSSIBLE' else None;projections=[]
        for qid in g['members']:
            target=qs[qid];ts=models[target['model_id']]['spec'];w=transport_options(cert,s,ts,[]) if cert else None;projections.append(dict(question_id=qid,model_id=target['model_id'],status=r['status'],witness=w));counts[r['status']]+=1
            if target['kind']=='KNOWN_BLIND_BASE' and r['status']=='IMPOSSIBLE':halt='KNOWN_CONTROL_REJECTED'
        path=out/'decisions'/('class_'+str(i).zfill(3)+'.json');dump(path,dict(signature=signature,source_question_id=source,auxiliary_result=r,original_certificate=cert,projections=projections));paths.append(path.as_posix());dump(out/'progress.json',dict(processed_classes=len(paths),registered_classes=len(classes),processed_questions=sum(counts.values()),counts=dict(counts),halt=halt,seconds=time.monotonic()-start));print(dict(phase='CUSTOM',index=i,status=r['status'],questions=len(projections),seconds=time.monotonic()-start),flush=True)
        if halt:break
    dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(paths)==len(classes) else 'TIME_OR_STOP_CENSORED',halt=halt,registered_questions=32,processed_questions=sum(counts.values()),registered_classes=len(classes),processed_classes=len(paths),counts=dict(counts),decision_paths=paths,seconds=time.monotonic()-start,no_old_keys_or_answers_parsed=True));assert not halt
def symbolic(formal):
    from src.statistics.compact_dictionary_dag_decision import CompactDictionaryDAGModel,CompactUniqueDictionaryDAGModel
    from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
    p=preflight();name='SYMBOLIC_FORMAL_UD' if formal else 'SYMBOLIC_ORDINARY';out=OUT/name;out.mkdir(exist_ok=False);(out/'decisions').mkdir();dump(out/'runtime_provenance.json',inspect_pinned_runtime());models,questions=inputs();start=time.monotonic();paths=[];counts=collections.Counter();compilations=[];halt=None
    for q in questions:
        remaining=p['phase_seconds']-(time.monotonic()-start)
        if remaining<=0 or Path(p['stop_marker']).exists():break
        s=models[q['model_id']]['spec'];assert not q['positive_queries'];fresh=len(set(s['atom_alphabet'])-{a for g in s['observed_option_groups'] for raw in g for a in raw});compiler=None
        if formal and fresh<len(s['unit_inventory']):r=dict(status='UNSUPPORTED_SCOPE',witness=None,negative_certificate=None,reason_unknown='FRESH_ATOMS_LESS_THAN_FULL_INVENTORY')
        else:
            cls=CompactUniqueDictionaryDAGModel if formal else CompactDictionaryDAGModel;compiler=cls(**s,timeout_ms=p['timeout_ms'],resource_limit=p['resource_limit'],max_compile_seconds=min(p['max_compile_seconds'],remaining),max_product_states=p['max_product_states'],max_trie_nodes=p['max_trie_nodes']);r=compiler.check([])
            if formal:r['legacy_no_global_UD_flag_describes_ordinary_base_only']=True
        compilations.append(dict(model_id=q['model_id'],compilation=compiler.compilation() if compiler else None,literal_pool=compiler.base.pool if formal and compiler else compiler.pool if compiler else None,fresh_atoms=fresh));dump(out/'compilations.json',compilations);path=out/'decisions'/(q['question_id']+'.json');dump(path,dict(question_id=q['question_id'],model_id=q['model_id'],kind=q['kind'],result=r,original_full_alphabet=True,no_old_keys_or_answers_parsed=True));paths.append(path.as_posix());counts[r['status']]+=1
        if q['kind']=='KNOWN_BLIND_BASE' and r['status']=='IMPOSSIBLE':halt='KNOWN_CONTROL_REJECTED'
        dump(out/'progress.json',dict(processed_questions=len(paths),registered_questions=32,counts=dict(counts),halt=halt,seconds=time.monotonic()-start));print(dict(phase=name,question=q['question_id'],kind=q['kind'],status=r['status'],seconds=time.monotonic()-start),flush=True)
        if halt:break
    dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(paths)==32 else 'TIME_OR_STOP_CENSORED',halt=halt,processed_questions=len(paths),registered_questions=32,counts=dict(counts),decision_paths=paths,seconds=time.monotonic()-start,no_old_keys_or_answers_parsed=True));assert not halt
