from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.word_power_necessities import match_word_feature_capacity,collision_allowed_power_coverage,power_eligible
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E660_'+n+'.json')['bindings'])
check_guard('E660_INDEPENDENT_POWER_INPUT_AUDIT');assert load('results/E660/v1/INPUT/independent_input_audit.json')['all_complete']
p=load('data/metadata/E660_preregistration.json');out=Path('results/E660/v1/ANALYSIS');out.mkdir(exist_ok=False);(out/'questions').mkdir();paths=[];counts=collections.Counter();start=time.monotonic();native=read('results/E660/v1/INPUT/native_type_powers.jsonl.gz')
for q in load('results/E660/v1/INPUT/questions.json'):
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    th={tuple(r['feature']):r['types'] for r in q['target_feature_counts']};sh={tuple(r['feature']):r['types'] for r in q['source_feature_counts']}
    r=collision_allowed_power_coverage(th,sh,q['L']) if q['family']=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS' else match_word_feature_capacity(th,sh,q['L'],q['family'])
    unsupported={t for t in th if not any(power_eligible(t,s,q['L'],q['family']) for s in sh)}
    no_edge=[dict(word=x['word'],feature=[x['power']['length'],x['power']['maximal_exponent']],occurrences=x['occurrences'],prior_type_ledger_index=x['prior_type_ledger_index']) for x in native if x['view']==q['witness_view'] and x['representation']==q['native_representation'] and (x['power']['length'],x['power']['maximal_exponent']) in unsupported]
    target=out/'questions'/(q['question_id']+'.json');dump(target,dict(question=q,result=r,no_edge_native_word_types=no_edge,word_membership_is_no_eligible_feature_not_error_label=True));paths.append(target.as_posix());counts[r['status']]+=1
dump(out/'summary.json',dict(status='COMPLETE' if len(paths)==216 else 'CENSORED',questions=len(paths),question_paths=paths,counts=dict(counts),seconds=time.monotonic()-start,no_shared_code_or_translation_found=True));print(dict(questions=len(paths),counts=dict(counts)))

