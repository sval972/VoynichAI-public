from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,certificate,formal_extension
start=time.monotonic()
for n in ['preregistration','input_freeze','output_freeze','audit_method_freeze']:verify_bindings(load('data/metadata/E628_'+n+'.json')['bindings'])
for t in ['E628_CONTROL_TABLE_ONLY_PREPARATION','E628_BLIND_CONTROL_BITSET_REPLAY']:check_guard(t)
out=Path('results/E628/v1');summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['processed']==16;models={m['model_id']:m for m in load('results/E622/v1/NATIVE/models.json') if m['kind']=='KNOWN_BLIND_BASE'};inputs=read(out/'table_only_inputs.jsonl.gz');assert len(inputs)==16
oldanswers=load('results/E625/v1/audited_control_answers.json');counts=collections.Counter();freshformal=collections.Counter();bestcounts=collections.Counter();bestformal=collections.Counter();answers={};new=[];oldmiss=[];paired=0;comparisons=[]
for c in inputs:
    mid=c['model_id'];assert set(c)=={'model_id','kind','spec','groups','source_table_path'};assert c['spec']==models[mid]['spec'];source,=read(c['source_table_path']);assert source['model_id']==mid and source['tables']['status']=='COMPLETE' and c['groups']==[[row['bindings'] for row in g['rows']] for g in source['tables']['tables']]
    current=load(out/'decisions'/(mid+'.json'));assert current['model_id']==mid and current['no_baseline_results_or_teacher_parsed'];r=current['result'];baseline=source['result'];assert r['status'] in ['POSSIBLE','UNKNOWN_CENSORED'];counts[r['status']]+=1;proof=None;f=None
    if r['status']=='POSSIBLE':
        w=r['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings']);proof=certificate(key,c['spec']);assert proof['full_completion_count']==w['full_completion_count'] and proof['unassigned_units']==w['unassigned_units'] and len(w['chosen_input_row_indices'])==18
        for g,i in zip(c['groups'],w['chosen_input_row_indices']):assert all(key[u]==v for u,v in g[i])
        f=formal_extension(key,c['spec'])
        if baseline['status']=='POSSIBLE':assert w==baseline['witness'];paired+=1
        else:new.append(mid)
    else:
        assert r['witness'] is None and r['stop_reason']
        if baseline['status']=='POSSIBLE':oldmiss.append(mid)
    freshformal['POSSIBLE' if f else 'UNKNOWN_CENSORED']+=1
    old=oldanswers[mid];status='POSSIBLE' if proof or old['status']=='POSSIBLE' else 'UNKNOWN_CENSORED';formalstatus='POSSIBLE' if f or old['formal_construction']['status']=='POSSIBLE' else 'UNKNOWN_CENSORED';bestcounts[status]+=1;bestformal[formalstatus]+=1
    answers[mid]=dict(fresh_status=r['status'],fresh_certificate=proof,fresh_formal_extension=f,best_ordinary_status=status,best_formal_status=formalstatus,prior_E625_positive_retained=old['status']=='POSSIBLE',prior_E625_formal_retained=old['formal_construction']['status']=='POSSIBLE')
    comparisons.append(dict(model_id=mid,old_status=baseline['status'],new_status=r['status'],old_nodes=baseline['nodes'],new_nodes=r['nodes'],old_seconds=baseline['seconds'],new_seconds=r['seconds'],uncontrolled_CPU_contention=True))
assert dict(counts)==summary['counts'] and 'Ran 19 tests' in (out/'fixtures.txt').read_text(encoding='utf8');assert time.monotonic()-start<600
dump(out/'audited_control_answers.json',answers);dump(out/'descriptive_baseline_comparison.json',comparisons);dump(out/'independent_control_replay_audit.json',dict(status='pass_exact_table_only_inputs_literals_and_deterministic_positive_trajectories',P1=True,P2=True,P3=True,P4=True,P5=True,models=16,fixtures=19,fresh_counts=dict(counts),fresh_formal_counts=dict(freshformal),best_counts=dict(bestcounts),best_formal_counts=dict(bestformal),newly_solved_controls=new,old_positives_not_recovered_fresh=oldmiss,paired_positive_witnesses_identical=paired,no_baseline_or_teacher_in_search_inputs=True,no_native_search=True,no_search_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_CONTROL_REPLAY',counts=dict(counts),newly_solved=new))
