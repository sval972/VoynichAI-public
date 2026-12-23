from pathlib import Path
import sys,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.complete_key_anchor_refinement import refine
p=load('data/metadata/E480_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E480/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_complete_key_anchor_refinement'],capture_output=True,text=True)
(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 10 tests' in q.stderr
systems=load('results/E475/v1/selected_systems.json');eligibility=[];records=[]
for sid,system in enumerate(systems):
    case=load('results/E475/v1/system_'+str(sid).zfill(2)+'.json')['cases'][0]
    assert case['control']=='correct'
    eligible=case['status']=='COMPLETE' and len(case['solutions'])>0
    eligibility.append(dict(system_id=sid,name=system['name'],mode=system['mode'],
      search_status=case['status'],keys_returned=len(case['solutions']),eligible=eligible,
      exclusion_reason=None if eligible else 'CENSORED_OR_EMPTY_NOT_COMPLETE_SET'))
    if not eligible:continue
    queries=[dict(source_word_index=v['source_word_index'],encoded=v['encoded'],truth=v['truth'])
             for v in load('results/E476/v1/system_'+str(sid).zfill(2)+'.json')]
    truth_index=case['solutions'].index(system['observed_truth_key'])
    arms={}
    for name,wrong in [('correct',False),('wrong_first_coherent_false',True)]:
        r=refine(case['solutions'],queries,max_anchors=8,wrong_first=wrong)
        r.update(truth_key_index=truth_index,truth_retained=truth_index in r['remaining_key_indices'],
                 complete_unique_true=r['remaining_key_indices']==[truth_index],
                 complete_unique_wrong=r['remaining_keys']==1 and truth_index not in r['remaining_key_indices'])
        if not wrong:
            assert r['truth_retained'] and all(truth_index in step['after_key_indices'] for step in r['steps'])
        elif r['steps']:
            assert not r['truth_retained'] and not r['steps'][0]['oracle_answer_correct']
        arms[name]=r
    records.append(dict(system_id=sid,name=system['name'],mode=system['mode'],arms=arms))
dump(o/'complete_eligibility_ledger.json',eligibility);dump(o/'refinement_records.json',records)
dump(o/'summary.json',dict(status='pass_execution',source_systems=12,eligible=len(records),
 excluded=12-len(records),initially_ambiguous=sum(r['arms']['correct']['initial_keys']>1 for r in records),
 correct_unique=sum(r['arms']['correct']['complete_unique_true'] for r in records),
 correct_still_ambiguous=sum(r['arms']['correct']['remaining_keys']>1 for r in records),
 false_anchors_exercised=sum(bool(r['arms']['wrong_first_coherent_false']['steps']) for r in records),
 false_unique=sum(r['arms']['wrong_first_coherent_false']['complete_unique_wrong'] for r in records),
 false_still_ambiguous=sum(bool(r['arms']['wrong_first_coherent_false']['steps']) and
                          r['arms']['wrong_first_coherent_false']['remaining_keys']>1 for r in records),
 body_seconds=time.monotonic()-start,source_truth_provided_not_discovered=True,native_values=False))
print(load(o/'summary.json'))
