from pathlib import Path
import sys,gzip,json,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.compact_dictionary_dag_decision import CompactUniqueDictionaryDAGModel
p=load('data/metadata/E608_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E608_input_freeze.json')['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));check_guard('E608_COMPACT_NATIVE_PREPARATION');out=Path('results/E608/v1/UD');dec=out/'decisions';dec.mkdir(exist_ok=False);models={m['model_id']:m['spec'] for m in load(out/'models.json')};start=time.monotonic();counts=collections.Counter();paths=[];current=None;compiler=None;compile_rows=[];halt=None;check_index=0;fresh=[]
with gzip.open(out/'questions.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        remaining=p['max_seconds']-(time.monotonic()-start)
        if remaining<=0 or Path(p['stop_marker']).exists():break
        q=json.loads(line)
        if current!=q['model_id']:
            current=q['model_id'];assert not q['positive_queries'];s=models[current];observed={c for g in s['observed_option_groups'] for raw in g for c in raw};fresh=sorted(set(s['atom_alphabet'])-observed);check_index=0;compiler=None
            if len(fresh)>=len(s['unit_inventory']):compiler=CompactUniqueDictionaryDAGModel(**s,timeout_ms=p['timeout_ms'],resource_limit=p['resource_limit'],max_compile_seconds=min(p['max_compile_seconds'],remaining),max_product_states=p['max_product_states'],max_trie_nodes=p['max_trie_nodes'])
            compile_rows.append(dict(model_id=current,scope_supported=compiler is not None,original_fresh_atoms=len(fresh),compilation=compiler.compilation() if compiler else None,literal_pool=compiler.base.pool if compiler else None));dump(out/'compilations.json',compile_rows)
        if time.monotonic()-start>=p['max_seconds']:break
        check_index+=1
        if compiler:r=compiler.check(q['positive_queries'])
        else:r=dict(status='UNSUPPORTED_SCOPE',native_status='NOT_RUN_FRESH_CAPACITY_SCOPE',reason_unknown='QUALIFIED_UNOBSERVED_ATOMS_LESS_THAN_FULL_UNIT_INVENTORY',witness=None,negative_certificate=None,solver_check_index=check_index,timeout_ms=p['timeout_ms'],resource_limit=p['resource_limit'],compilation=dict(status='UNSUPPORTED_SCOPE',true_domain_size=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1)),original_fresh_atoms=len(fresh)),formal_UD_required=True,seconds=0)
        r['legacy_no_global_UD_flag_describes_ordinary_base_only']=True;path=dec/(q['question_id']+'.json');dump(path,dict(question_id=q['question_id'],model_id=current,result=r,original_alphabet_direct_check=True,prior_answers_and_teacher_keys_not_parsed=True,ordinary_known_teacher_not_assumed_UD=True));paths.append(path.as_posix());counts[r['status']]+=1;dump(out/'progress.json',dict(processed=len(paths),registered=512,counts=dict(counts),compiled_models=len(compile_rows),seconds=time.monotonic()-start))
        if len(paths)%8==0:print(dict(phase='UD',processed=len(paths),counts=dict(counts),seconds=time.monotonic()-start),flush=True)
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==512 else 'STOP_REQUESTED' if Path(p['stop_marker']).exists() else 'TIME_CENSORED',halt=halt,processed=len(paths),registered=512,counts=dict(counts),compiled_models=len(compile_rows),decision_paths=paths,seconds=time.monotonic()-start,no_prior_answers_parsed=True,no_alphabet_class_or_source_transport=True,unsupported_scope_not_negative=True))
