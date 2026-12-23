from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.forced_dictionary_extension import extend_dictionary
for n in ['preregistration','qualification_code_freeze','preparation_code_freeze','input_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
check_guard('E664_INDEPENDENT_EXTENSION_INPUT_AUDIT');assert load('results/E664/v1/INPUT/independent_input_audit.json')['all_complete']
p=load('data/metadata/E664_preregistration.json');out=Path('results/E664/v1/EXTENSION');out.mkdir(exist_ok=False);(out/'cases').mkdir();start=time.monotonic();paths=[];counts=collections.Counter()
for c in load('results/E664/v1/INPUT/cases_without_answers.json'):
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    words=[r['units'] for r in read(c['learning_path'])];dictionary=load(c['dictionary_path'])
    result=extend_dictionary(words,dictionary,c['unit_inventory'],c['alphabet'],c['max_expansion'],c['seed_bindings'],max_checks=p['max_checks'],max_word_steps=p['max_word_steps'],max_rounds=p['max_rounds'])
    target=out/'cases'/(c['case_id']+'.json');dump(target,dict(case=c,result=result,teacher_or_learning_labels_not_loaded=True));paths.append(target.as_posix());counts[result['status']]+=1
    print(dict(case_id=c['case_id'],status=result['status'],seed=len(c['seed_bindings']),final=len(result['final_bindings']),rounds=len(result['rounds']),checks=result['candidate_membership_checks']),flush=True)
    assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==12 else 'PHASE_CENSORED',cases=len(paths),planned=12,case_paths=paths,counts=dict(counts),seconds=time.monotonic()-start,case_censors_preserved=True));print(dict(cases=len(paths),counts=dict(counts)))

