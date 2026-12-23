from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.modular_chunk_necessity import constant_chunk_counts
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E675_'+n+'.json')['bindings'])
check_guard('E675_INDEPENDENT_AUTHENTIC_COUNT_INPUT');assert load('results/E675/v1/INPUT/independent_audit.json')['all_complete'];p=load('data/metadata/E675_preregistration.json');m=load('results/E675/v1/INPUT/count_matrices.json');out=Path('results/E675/v1/ANALYSIS');out.mkdir(exist_ok=False);start=time.monotonic();paths=[];counts=collections.Counter()
for q in load('results/E675/v1/INPUT/questions.json'):
    r=constant_chunk_counts(m['A'],m['answers'][q['answer_view']]['B'],q['prime'],should_stop=lambda:Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']);path=out/(q['question_id']+'.json');dump(path,dict(question=q,result=r));paths.append(path.as_posix());counts[r['status']]+=1;print(dict(question=q['question_id'],status=r['status'],rows_processed=r['rows_processed']),flush=True)
    if r['status']=='CENSORED':break
dump(out/'summary.json',dict(status='COMPLETE' if len(paths)==4 and not counts['CENSORED'] else 'CENSORED',questions=len(paths),question_paths=paths,counts=dict(counts),seconds=time.monotonic()-start));assert sum(x.stat().st_size for x in out.iterdir())<=p['max_artifact_bytes']
