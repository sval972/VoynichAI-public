from pathlib import Path
import gzip,json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E708_full_completion_oracle import independent_forecast
from tools.E708_direct_placement_oracle import placements_and_maps
from tools.E707_full_key_oracle import evaluate
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','transfer_qualification_code_freeze']:verify_bindings(load('data/metadata/E708_'+n+'.json')['bindings'])
check_guard('E708_PARTIAL_MAP_CONSENSUS_QUALIFICATION');rows=[]
with gzip.open('results/E708/v1/QUALIFICATION/all_questions.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:rows.append(json.loads(line))
assert len(rows)==512;keys=emitted=forced=0
for i,r in enumerate(rows):
    assert r['case']==i;value,n=independent_forecast(r['units'],r['maps'],r['alphabet'],r['observed_scope']);assert value==r['result'] and n==r['distinct_full_completions'];keys+=n;emitted+=sum(p['status']=='EMIT' for p in value['positions']);forced+=sum(p['conditional_unique_uncovered'] for p in value['positions'])
assert (keys,emitted,forced)==(1875,328,15)
count=0;products=0
for line in Path('results/E707/v1/all_case_results.jsonl').read_text(encoding='utf8').splitlines():
    r=json.loads(line)
    for kind in ['base','relaxed']:
        q=r[kind+'_request'];a,n=placements_and_maps(q);b,_,_=evaluate(q);assert a==b;count+=1;products+=n
assert count==1024
dump(Path('results/E708/v1/QUALIFICATION/independent_audit.json'),dict(all_complete=True,forecast_cases=512,full_completion_instances=keys,explicit_emission_instances=emitted,conditional_unique_uncovered_not_emitted=forced,placement_cases=1024,placement_cartesian_combinations=products,all_full_key_oracle_equal=True,before_selected_source_values=True));print(dict(forecasts=512,placements=1024,all_complete=True))
