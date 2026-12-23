"""E611 orchestration only; all decision engines retain their qualified versions."""
from pathlib import Path
import gzip,json,collections,math,time
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard

OUT=Path('results/E611/v1')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
def inputs():
    return ({m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')},read('results/E610/v1/questions.jsonl.gz'))
def verify():
    p=load('data/metadata/E611_preregistration.json');verify_bindings(p['bindings'])
    return p
def evidence():
    cases={c['question_id']:c for c in read('results/E614/v1/cases.jsonl.gz')}
    formal={load(path)['question_id']:load(path) for path in load('results/E608/v1/UD/summary.json')['decision_paths']}
    derived=load('results/E614/v1/best_formal_question_evidence_AUDIT_DERIVED.json')
    records={}
    for qid,c in cases.items():
        negatives=[];seeds=[]
        if c['negative_refs']:negatives.append(dict(family='ORDINARY',premise_id=qid+'_ORD_NEG',source_refs=c['negative_refs']))
        for i,v in enumerate(c['positive_variants']):seeds.append(dict(family='ORDINARY',premise_id=qid+'_ORD_KEY_'+str(i),bindings=v['bindings'],source_refs=v['source_refs']))
        row=formal[qid];r=row['result'];ref=dict(source_path='results/E608/v1/UD/decisions/'+qid+'.json',source_id=qid,status=r['status'])
        if r['status']=='IMPOSSIBLE':negatives.append(dict(family='FORMAL_UD',premise_id=qid+'_UD_NEG',source_refs=[ref]))
        elif r['status']=='POSSIBLE':seeds.append(dict(family='FORMAL_UD',premise_id=qid+'_UD_FRESH_KEY',bindings=r['witness']['bindings'],source_refs=[ref]))
        w=derived[qid]['positive_certificate']
        if w:seeds.append(dict(family='FORMAL_UD',premise_id=qid+'_UD_DERIVED_KEY',bindings=w['bindings'],source_refs=[dict(source_path='results/E614/v1/best_formal_question_evidence_AUDIT_DERIVED.json',source_id=qid,status='POSSIBLE')]))
        records[qid]=dict(negative_premises=negatives,positive_seeds=seeds)
    return records
def prepare():
    import io,unittest
    from datetime import datetime,timezone
    from src.statistics.positive_constraint_extension import derive_extension
    from src.statistics.positive_option_capacity_adapter import option_signature,reduce_options
    p=verify();start=time.monotonic()
    for eid in ['E608','E613','E614','E610']:assert load('results/'+eid+'/retention_validation.json')['status'].startswith('pass')
    for eid in ['E608','E614']:verify_bindings(load('data/metadata/'+eid+'_output_freeze.json')['bindings'])
    OUT.mkdir(parents=True,exist_ok=False);stream=io.StringIO()
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in p['test_modules'])
    tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(OUT/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful()
    models,questions=inputs();oldmodels={m['model_id']:m['spec'] for m in load('results/E605/v1/models.json')};oldqs={q['question_id']:q for q in read('results/E605/v1/questions.jsonl.gz')};prior=evidence();records=[];classes={};counts={f:collections.Counter() for f in ['ORDINARY','FORMAL_UD']}
    for q in questions:
        qid=q['question_id'];oldqid=q['origin_E605_question_id'];s=models[q['model_id']];old=oldmodels[q['original_model_id']];oq=oldqs[oldqid];assert oq['model_id']==q['original_model_id']
        ev=prior[oldqid];families={}
        for family in counts:
            attempts=[]
            for item in ev['negative_premises']+ev['positive_seeds']:
                positive='bindings' in item
                r=derive_extension(old,s,oq['positive_queries'],q['positive_queries'],'POSSIBLE' if positive else 'IMPOSSIBLE',item['family'],family,item['premise_id'],dict(bindings=item['bindings']) if positive else None)
                attempts.append(dict(premise=item,result=r))
            statuses={a['result']['status'] for a in attempts};assert not {'POSSIBLE','IMPOSSIBLE'}<=statuses
            st='POSSIBLE' if 'POSSIBLE' in statuses else 'IMPOSSIBLE' if 'IMPOSSIBLE' in statuses else 'NEEDS_SEARCH';win=next((a['result']['witness'] for a in attempts if a['result']['status']=='POSSIBLE'),None)
            families[family]=dict(status=st,witness=win,attempts=attempts);counts[family][st]+=1
        sig=option_signature(s,q['positive_queries']);reduced=reduce_options(s,q['positive_queries']);assert reduced['status']=='EQUIVALENT_POSITIVE_OPTION_EXISTENCE' and reduced['auxiliary_domain']<=4096
        group=classes.setdefault(sig['sha256'],dict(representative_question_id=qid,members=[],payload=sig['payload']));group['members'].append(qid)
        records.append(dict(question_id=qid,model_id=q['model_id'],old_question_id=oldqid,families=families,ordinary_signature=sig['sha256'],auxiliary_alphabet=reduced['auxiliary_model']['atom_alphabet'],original_domain=reduced['original_domain'],auxiliary_domain=reduced['auxiliary_domain']))
        assert time.monotonic()-start<p['preparation_seconds']
    for group in classes.values():
        members=[r for r in records if r['question_id'] in group['members']];statuses={r['families']['ORDINARY']['status'] for r in members};assert not {'POSSIBLE','IMPOSSIBLE'}<=statuses
        group['proof_source_question_id']=next((r['question_id'] for r in members if r['families']['ORDINARY']['status'] in ['POSSIBLE','IMPOSSIBLE']),None)
    savegz(OUT/'prepared_cases.jsonl.gz',records);dump(OUT/'ordinary_classes.json',classes);dump(OUT/'preparation_summary.json',dict(questions=len(records),models=len(models),classes=len(classes),fixtures=tr.testsRun,derived_counts={f:dict(v) for f,v in counts.items()},fresh_ordinary_classes=sum(g['proof_source_question_id'] is None for g in classes.values()),fresh_formal_questions=counts['FORMAL_UD']['NEEDS_SEARCH'],seconds=time.monotonic()-start))
    paths=[x.as_posix() for x in OUT.iterdir() if x.is_file()];dump(Path('data/metadata/E611_input_freeze.json'),dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_fresh_eighteen_group_search=True,bindings={x:sha(x) for x in paths}));print(load(OUT/'preparation_summary.json'))
def run_ordinary():
    from src.statistics.lazy_inverse_option_decision import decide_options
    from src.statistics.positive_option_capacity_adapter import transport_options
    from src.statistics.compact_dictionary_dag_decision import CompactDictionaryDAGModel
    from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
    p=verify();verify_bindings(load('data/metadata/E611_input_freeze.json')['bindings']);check_guard('E611_EIGHTEEN_INPUT_PREPARATION_V2');out=OUT/'ORDINARY';out.mkdir(exist_ok=False);(out/'decisions').mkdir();dump(out/'runtime_provenance.json',inspect_pinned_runtime());models,questions=inputs();qs={q['question_id']:q for q in questions};cases={c['question_id']:c for c in read(OUT/'prepared_cases.jsonl.gz')};classes=load(OUT/'ordinary_classes.json');start=time.monotonic();paths=[];counts=collections.Counter();halt=None
    for index,(signature,g) in enumerate(classes.items()):
        if time.monotonic()-start>=p['phase_seconds'] or Path(p['stop_marker']).exists():break
        source=g['proof_source_question_id'] or g['representative_question_id'];q=qs[source];c=cases[source];s=models[q['model_id']];proof=c['families']['ORDINARY'];confirmation=None
        if g['proof_source_question_id']:r=dict(status=proof['status'],witness=proof['witness'],negative_certificate='AUTHENTICATED_PREFIX_NEGATIVE' if proof['status']=='IMPOSSIBLE' else None);method='E613_PREFIX_PROOF'
        else:
            aux=dict(s,atom_alphabet=c['auxiliary_alphabet']);r=decide_options(**aux,queries=q['positive_queries'],max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=min(p['question_seconds'],p['phase_seconds']-(time.monotonic()-start)));method='FRESH_E598_EXACT_AUXILIARY_SEARCH'
            if r['status']=='POSSIBLE':r=dict(r,witness=transport_options(r['witness'],aux,s,q['positive_queries']))
            elif r['status']=='IMPOSSIBLE':
                remaining=p['phase_seconds']-(time.monotonic()-start)
                if remaining>0:
                    compiler=CompactDictionaryDAGModel(**s,**symbolic_caps(p,remaining));confirmation=compiler.check(q['positive_queries']);assert confirmation['status']!='POSSIBLE','INDEPENDENT_ORDINARY_CONTRADICTION'
        projections=[]
        for member in g['members']:
            target=qs[member];ts=models[target['model_id']];w=transport_options(r['witness'],s,ts,q['positive_queries']) if r['status']=='POSSIBLE' else None
            if w:assert w['transported_queries']==target['positive_queries']
            projections.append(dict(question_id=member,model_id=target['model_id'],status=r['status'],witness=w))
            counts[r['status']]+=1
            if r['status']=='IMPOSSIBLE' and any(ref['kind'].startswith('KNOWN') for ref in target['origin_refs']):halt='KNOWN_ORDINARY_CONTROL_REJECTED'
        path=out/'decisions'/('class_'+str(index).zfill(3)+'.json');dump(path,dict(signature=signature,source_question_id=source,method=method,result=r,independent_original_confirmation=confirmation,projections=projections));paths.append(path.as_posix());dump(out/'progress.json',dict(processed_classes=len(paths),registered_classes=len(classes),processed_questions=sum(counts.values()),counts=dict(counts),seconds=time.monotonic()-start,halt=halt));print(dict(phase='ORDINARY',index=index,method=method,status=r['status'],questions=len(projections),seconds=time.monotonic()-start),flush=True)
        if halt:break
    dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(paths)==len(classes) else 'STOP_REQUESTED' if Path(p['stop_marker']).exists() else 'TIME_CENSORED',halt=halt,registered_questions=512,processed_questions=sum(counts.values()),registered_classes=len(classes),processed_classes=len(paths),counts=dict(counts),decision_paths=paths,seconds=time.monotonic()-start));assert not halt
def symbolic_caps(p,remaining):return dict(timeout_ms=p['timeout_ms'],resource_limit=p['resource_limit'],max_compile_seconds=min(p['max_compile_seconds'],remaining),max_product_states=p['max_product_states'],max_trie_nodes=p['max_trie_nodes'])
def run_UD():
    from src.statistics.compact_dictionary_dag_decision import CompactUniqueDictionaryDAGModel
    from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
    p=verify();verify_bindings(load('data/metadata/E611_input_freeze.json')['bindings']);check_guard('E611_EIGHTEEN_INPUT_PREPARATION_V2');out=OUT/'FORMAL_UD';out.mkdir(exist_ok=False);(out/'decisions').mkdir();dump(out/'runtime_provenance.json',inspect_pinned_runtime());models,questions=inputs();cases={c['question_id']:c for c in read(OUT/'prepared_cases.jsonl.gz')};start=time.monotonic();paths=[];counts=collections.Counter();current=None;compiler=None;compilations=[]
    for q in questions:
        remaining=p['phase_seconds']-(time.monotonic()-start)
        if remaining<=0 or Path(p['stop_marker']).exists():break
        if current!=q['model_id']:current=q['model_id'];compiler=None;assert not q['positive_queries']
        s=models[current];proof=cases[q['question_id']]['families']['FORMAL_UD'];F=len(set(s['atom_alphabet'])-{c for g in s['observed_option_groups'] for raw in g for c in raw});assert F>=len(s['unit_inventory'])
        if proof['status']!='NEEDS_SEARCH':r=dict(status=proof['status'],witness=proof['witness'],negative_certificate='AUTHENTICATED_PREFIX_NEGATIVE' if proof['status']=='IMPOSSIBLE' else None);method='E613_PREFIX_PROOF'
        else:
            if compiler is None:
                compiler=CompactUniqueDictionaryDAGModel(**s,**symbolic_caps(p,remaining));compilations.append(dict(model_id=current,compilation=compiler.compilation(),literal_pool=compiler.base.pool));dump(out/'compilations.json',compilations)
            r=compiler.check(q['positive_queries']);r['legacy_no_global_UD_flag_describes_ordinary_base_only']=True;method='FRESH_E607_ORIGINAL_FORMAL_UD'
        path=out/'decisions'/(q['question_id']+'.json');dump(path,dict(question_id=q['question_id'],model_id=current,method=method,result=r,full_original_alphabet=True,old_bindings_not_fresh_constraints=True));paths.append(path.as_posix());counts[r['status']]+=1;dump(out/'progress.json',dict(processed_questions=len(paths),registered_questions=512,counts=dict(counts),compiled_models=len(compilations),seconds=time.monotonic()-start))
        if len(paths)%8==0:print(dict(phase='FORMAL_UD',processed=len(paths),counts=dict(counts),seconds=time.monotonic()-start),flush=True)
    dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==512 else 'STOP_REQUESTED' if Path(p['stop_marker']).exists() else 'TIME_CENSORED',halt=None,registered_questions=512,processed_questions=len(paths),counts=dict(counts),compiled_models=len(compilations),decision_paths=paths,seconds=time.monotonic()-start))
