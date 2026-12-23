from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.word_power_necessities import match_word_feature_capacity,collision_allowed_power_coverage,power_eligible
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E671_'+n+'.json')['bindings'])
check_guard('E671_INDEPENDENT_LOCAL_INPUT_AUDIT_V2');assert load('results/E671/v1/INPUT/independent_audit.json')['all_complete']
p=load('data/metadata/E671_preregistration.json');out=Path('results/E671/v1/ANALYSIS');out.mkdir(exist_ok=False);(out/'questions').mkdir();paths=[];counts=collections.Counter();start=time.monotonic();native=list(read('results/E671/v1/INPUT/native_types.jsonl.gz'))
for q in load('results/E671/v1/INPUT/questions.json'):
    if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:break
    th={tuple(x['feature']):x['types'] for x in q['target_feature_counts']};sh={tuple(x['feature']):x['types'] for x in q['source_feature_counts']}
    r=collision_allowed_power_coverage(th,sh,q['L']) if q['family']=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS' else match_word_feature_capacity(th,sh,q['L'],q['family'])
    noedge={t for t in th if not any(power_eligible(t,u,q['L'],q['family']) for u in sh)}
    members=[dict(word=x['word'],feature=[x[q['representation']+'_power']['length'],x[q['representation']+'_power']['maximal_exponent']],E670_type_index=x['E670_type_index']) for x in native if x['cohort']==q['cohort'] and x['source_id']==q['source_id'] and (x[q['representation']+'_power']['length'],x[q['representation']+'_power']['maximal_exponent']) in noedge]
    path=out/'questions'/(q['question_id']+'.json');dump(path,dict(question=q,result=r,no_feature_neighbor_word_types=members,unsupported_is_not_error_or_exception_label=True));paths.append(path.as_posix());counts[r['status']]+=1
dump(out/'summary.json',dict(status='COMPLETE' if len(paths)==432 else 'CENSORED',questions=len(paths),question_paths=paths,counts=dict(counts),seconds=time.monotonic()-start));print(dict(questions=len(paths),counts=dict(counts)))
