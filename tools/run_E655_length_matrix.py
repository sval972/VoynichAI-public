from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.length_capacity_matching import match_length_capacity
for n in ['preregistration','qualification_code_freeze','preparation_code_freeze','input_freeze','input_audit_freeze']:verify_bindings(load('data/metadata/E655_'+n+'.json')['bindings'])
check_guard('E655_INDEPENDENT_LENGTH_INPUT_AUDIT');p=load('data/metadata/E655_preregistration.json');out=Path('results/E655/v1/ANALYSIS');out.mkdir(exist_ok=False);(out/'questions').mkdir();start=time.monotonic();paths=[];counts=collections.Counter()
for c in load('results/E655/v1/INPUT/questions.json'):
    if time.monotonic()-start>=p['phase_seconds'] or Path(p['stop_marker']).exists():break
    if c['supported']:r=match_length_capacity({int(k):v for k,v in c['target_length_counts'].items()},{int(k):v for k,v in c['source_length_counts'].items()},c['max_expansion'])
    else:r=dict(status='NOT_READY',reasons=c['not_ready_reasons'])
    path=out/'questions'/(c['question_id']+'.json');dump(path,dict(question_id=c['question_id'],witness_view=c['witness_view'],vocabulary_view=c['vocabulary_view'],max_expansion=c['max_expansion'],result=r,total_type_capacity_excluded=c['total_type_capacity_excluded'],no_key_search_or_language_claim=True));paths.append(path.as_posix());counts[r['status']]+=1
    assert sum(q.stat().st_size for q in out.rglob('*') if q.is_file())<p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==36 else 'CENSORED',questions=len(paths),planned=36,question_paths=paths,counts=dict(counts),seconds=time.monotonic()-start));print(dict(questions=len(paths),counts=dict(counts)))
