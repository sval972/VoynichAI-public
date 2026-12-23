from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.bounded_lexical_omissions import extend_with_omissions
from src.statistics.forced_dictionary_extension import extend_dictionary
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E666_'+n+'.json')['bindings'])
check_guard('E666_INDEPENDENT_ORACLE_INPUT_AUDIT');assert load('results/E666/v1/INPUT/independent_input_audit.json')['all_complete']
p=load('data/metadata/E666_preregistration.json');out=Path('results/E666/v1/TRANSFER');out.mkdir(exist_ok=False);(out/'cases').mkdir();paths=[];counts=collections.Counter();start=time.monotonic()
for c in load('results/E666/v1/INPUT/cases_without_paired_labels.json'):
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    learning=read(c['learning_path']);dictionary=load(c['dictionary_path']);selected=[learning[i]['units'] for i in c['lexical_constraint_word_ids']]
    args=dict(words=selected,dictionary=dictionary,units=c['unit_inventory'],alphabet=c['alphabet'],L=c['max_expansion'],seed=c['seed_bindings'],max_checks=p['max_checks'],max_word_steps=p['max_word_steps'],max_rounds=p['max_rounds'])
    result=extend_with_omissions(**args,B=c['omission_budget']) if c['arm']=='COUNT_ONLY' else extend_dictionary(**args)
    target=out/'cases'/(c['case_id']+'.jsonl.gz');savegz(target,[dict(case=c,result=result,original_learning_word_types=c['learning_word_types'],lexical_constraint_word_ids=c['lexical_constraint_word_ids'],lexically_unconstrained_word_ids=c['lexically_unconstrained_word_ids'],paired_meanings_and_teacher_maps_not_read=True)]);paths.append(target.as_posix());counts[result['status']]+=1
    print(dict(case_id=c['case_id'],status=result['status'],seed=len(c['seed_bindings']),final=len(result['final_bindings']),rounds=len(result['rounds']),checks=result['candidate_membership_checks']),flush=True)
    assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==12 else 'PHASE_CENSORED',new_cases=len(paths),planned=12,case_paths=paths,counts=dict(counts),seconds=time.monotonic()-start,original_strict_cases_linked_not_rerun=True));print(dict(cases=len(paths),counts=dict(counts)))

