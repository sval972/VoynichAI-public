from pathlib import Path
import sys,time,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E411_reading_equivalence import group_readings
from tools.E409_bounded_bitset_blocks import solve
from tools.E410_forward_checks import validate_solution
reg=load('data/metadata/E411_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E411/v1');assert not R.exists();R.mkdir(parents=True);t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E411_reading_equivalence'));assert t.wasSuccessful() and t.testsRun==7;dump(R/'fixtures.json',dict(tests=7,errors=0,failures=0));cases={z['case_id']:z for z in load('results/E407/v1/cases.json')};scopes=load('results/E410/v1/all_classifications.json');summary=[];first_multiple=None;first_false=None;totalkeys=0
for scope in scopes:
    rid=scope['run_id'];inputpath='results/E410/v1/'+rid+'.jsonl.gz';source=readgz(inputpath)[0];case=cases[scope['case_id']];result=source['result'];groups=group_readings(result['solutions'],result['status'],case['selected_plain_words']);indices=[i for g in groups['groups'] for i in g['solution_indices']];assert sorted(indices)==list(range(len(result['solutions']))) and len(indices)==len(set(indices));totalkeys+=len(indices)
    if first_multiple is None and groups['multiple_keys_same_reading_groups']:
        g=next(g for g in groups['groups'] if g['key_count']>1);first_multiple=dict(run_id=rid,status=result['status'],group=g,first_two_keys=[result['solutions'][i] for i in g['solution_indices'][:2]],original_true_words=case['selected_plain_words'])
    if first_false is None and groups['classification']=='FALSE_UNIQUE_READING':first_false=dict(run_id=rid,omitted_word=source['omitted_word'],groups=groups,original_true_words=case['selected_plain_words'])
    savegz(R/(rid+'_groups.jsonl.gz'),[dict(run_id=rid,case_id=case['case_id'],view=case['view'],source_answer_path=inputpath,source_answer_sha256=sha(inputpath),true_plaintext_words=case['selected_plain_words'],grouping=groups)])
    compact={k:v for k,v in groups.items() if k!='groups'};compact.update(run_id=rid,view=case['view'],omission_slot=scope['omission_slot'],omitted_word=scope['omitted_word']);summary.append(compact);dump(R/'progress.json',dict(completed_runs=len(summary),keys_grouped=totalkeys,seconds=time.perf_counter()-start));assert time.perf_counter()-start<600
dump(R/'all_run_summaries.json',summary);dump(R/'first_multiple_key_reading_example.json',first_multiple);dump(R/'first_false_unique_reading_example.json',first_false)
toy=[]
for label,vocabulary,truth,cap in [('same_reading',['AB'],['AB'],50000),('false_reading',['AB'],['BA'],50000),('two_readings',['AB','BA'],['AB'],50000),('censored',['AB','BA'],['AB'],1)]:
    result=solve(['abcd'],vocabulary,3,solution_cap=cap)['result']
    for solution in result['solutions']:validate_solution(solution,['abcd'],set(vocabulary))
    grouped=group_readings(result['solutions'],result['status'],truth);toy.append(dict(label=label,result=result,truth=truth,grouping=grouped))
assert toy[0]['grouping']['keys_found']==3 and toy[0]['grouping']['classification']=='TRUE_UNIQUE_READING' and not toy[0]['grouping']['unique_key_certified'];assert toy[1]['grouping']['classification']=='FALSE_UNIQUE_READING' and toy[1]['grouping']['keys_found']==3;assert toy[2]['grouping']['keys_found']==6 and toy[2]['grouping']['reading_groups_found']==2;assert toy[3]['grouping']['classification']=='CENSORED' and not toy[3]['grouping']['unique_reading_certified'];savegz(R/'toy_controls.jsonl.gz',toy)
classes=collections.Counter(z['classification'] for z in summary);multi=sum(z['multiple_keys_same_reading_groups']>0 for z in summary);pred=dict(T1='PASS',T2='PASS',T3='PASS',T4='PASS' if multi else 'FAIL',T5='PASS');assert len(summary)==112 and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_cap_bytes']
dump(R/'producer_summary.json',dict(status='complete_pending_independent_audit',runs=112,retained_answer_keys=totalkeys,classification_counts=dict(classes),runs_with_multiple_keys_same_literal_reading=multi,false_unique_reading_complete_runs=classes['FALSE_UNIQUE_READING'],certified_complete_runs=sum(z['status']=='COMPLETE' for z in summary),capped_lower_bound_runs=sum(z['status']=='CENSORED' for z in summary),predictions=pred,no_semantic_native_or_language_claim=True,seconds=time.perf_counter()-start,artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file())));print(load(R/'producer_summary.json'))
