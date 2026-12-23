from pathlib import Path
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E409_bounded_bitset_blocks import solve
from tools.E412_unknown_reading_groups import group_unknown
reg=load('data/metadata/E412_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E412/v1');assert not R.exists();R.mkdir(parents=True)
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(z) for z in ['tests.test_E409_bounded_bitset_blocks','tests.test_E410_forward_checks','tests.test_E412_unknown_reading_groups']]);test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==18;dump(R/'fixtures.json',dict(tests=18,errors=0,failures=0));oldreg=load('data/metadata/E378_preregistration.json');selected=load('results/E378/v1/selected_source_nodes.json');assert [z['rank']['token'] for z in selected]==oldreg['queries']==reg['queries'];dump(R/'native_input_references.json',dict(selected_source_nodes_path='results/E378/v1/selected_source_nodes.json',sha256=sha('results/E378/v1/selected_source_nodes.json'),witness_references_path='results/E378/v1/source_witness_references.json',witness_sha256=sha('results/E378/v1/source_witness_references.json'),queries=reg['queries'],all6_required=True,source_and_unit_truth_unknown=True,no_new_image_or_protected_research_values=True))
voc=load('results/E377/v1/fitting_vocabularies.json');summaries=[];nesting=[]
for view,count in zip(reg['views'],reg['source_types']):
    words=[z['word'] for z in voc[view]];assert len(words)==count;previous=None
    for maximum in [1,2,3]:
        rid=view+'_max_'+str(maximum)
        def roots_ready(event):
            savegz(R/(rid+'_roots_before_join.jsonl.gz'),[dict(run_id=rid,root_domains=event['root_domains'],complete=True)]);dump(R/(rid+'_root_checkpoint.json'),dict(run_id=rid,root_counts=event['root_candidate_counts'],roots_complete_before_join=True,seconds=time.perf_counter()-start))
        output=solve(reg['queries'],words,maximum,solution_cap=50000,node_cap=500000,root_visit_cap=1000000,compatibility_cap=10000000,seconds_cap=30,progress=roots_ready);result=output['result'];savegz(R/(rid+'.jsonl.gz'),[dict(run_id=rid,view=view,maximum=maximum,output=output)]);groups=group_unknown(result['solutions'],result['status']);savegz(R/(rid+'_reading_groups.jsonl.gz'),[groups]);keys={tuple(tuple(z) for z in s['key']) for s in result['solutions']}
        if maximum==1:
            old=load('results/E378/v1/'+view+'_prefix_6.json')['result'];assert result['status']==old['status']=='COMPLETE' and result['root_candidate_counts']==old['root_candidate_counts'] and keys=={tuple(tuple(z) for z in k) for k in old['partial_keys']}
        if previous is not None:
            if previous['status']==result['status']=='COMPLETE':assert previous['keys']<=keys;status='PASS'
            else:status='UNKNOWN_CENSORED'
            nesting.append(dict(view=view,from_maximum=maximum-1,to_maximum=maximum,status=status))
        previous=dict(status=result['status'],keys=keys);summaries.append(dict(run_id=rid,view=view,maximum=maximum,status=result['status'],keys_found=len(keys),reading_groups_found=groups['reading_groups_found'],model_classification=groups['classification'],model_unique_reading=groups['model_unique_reading'],historical_truth='UNKNOWN',root_counts=result['root_candidate_counts'],nodes=result['nodes'],resources=output['resource_accounting']));dump(R/'progress.json',dict(completed=len(summaries),last=rid,seconds=time.perf_counter()-start));print(summaries[-1],flush=True)
        if time.perf_counter()-start>600 or sum(p.stat().st_size for p in R.rglob('*') if p.is_file())>reg['artifact_cap_bytes']:
            dump(R/'incomplete.json',dict(reason='fixed total cooperative time or artifact budget',completed=len(summaries),all_retained=True));sys.exit(2)
dump(R/'all_run_summaries.json',summaries);dump(R/'nested_key_comparisons.json',nesting);dump(R/'producer_summary.json',dict(status='complete_pending_independent_audit',runs=12,queries=reg['queries'],all6_required_all4_inventories=True,predictions=dict(N1='PASS',N2='UNKNOWN_CENSORED' if any(z['status']=='UNKNOWN_CENSORED' for z in nesting) else 'PASS',N3='PENDING_AUDIT',N4='PASS',N5='PENDING_AUDIT'),complete_scopes=sum(z['status']=='COMPLETE' for z in summaries),censored_scopes=sum(z['status']=='CENSORED' for z in summaries),counts_not_language_scores=True,exploratory_no_adopted_native_key_units_or_meaning=True,old_false_uniqueness_and_censor_risks_preserved=True,seconds=time.perf_counter()-start,artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file())));print(load(R/'producer_summary.json'))
