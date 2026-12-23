from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.directional_length_necessities import match_directional_capacity,collision_allowed_coverage
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E659_'+n+'.json')['bindings'])
check_guard('E659_INDEPENDENT_DIRECTION_INPUT_AUDIT');assert load('results/E659/v1/INPUT/independent_input_audit.json')['all_complete']
p=load('data/metadata/E659_preregistration.json');out=Path('results/E659/v1/ANALYSIS');out.mkdir(exist_ok=False);(out/'questions').mkdir();start=time.monotonic();paths=[];counts=collections.Counter()
for q in load('results/E659/v1/INPUT/questions.json'):
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    th={int(k):v for k,v in q['target_length_counts'].items()};sh={int(k):v for k,v in q['source_length_counts'].items()}
    r=collision_allowed_coverage(th,sh,q['L']) if q['family']=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS' else match_directional_capacity(th,sh,q['L'],q['family'])
    target=out/'questions'/(q['question_id']+'.json');dump(target,dict(question=q,result=r));paths.append(target.as_posix());counts[r['status']]+=1
dump(out/'summary.json',dict(status='COMPLETE' if len(paths)==216 else 'CENSORED',questions=len(paths),question_paths=paths,counts=dict(counts),seconds=time.monotonic()-start,no_key_or_glyph_language_inference=True));print(dict(questions=len(paths),counts=dict(counts)))

