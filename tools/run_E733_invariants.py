from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
import sys,time,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.junction_path_invariants import source_invariants,attribute
from tests.test_junction_path_invariants import TestJunctionPathInvariants
reg=load('data/metadata/E733_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E733_code_freeze.json')['bindings'])
out=Path('results/E733/v1');assert not out.exists();out.mkdir(parents=True);start=time.perf_counter()
s=io.StringIO();test=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestJunctionPathInvariants));dump(out/'scientific_tests.json',dict(tests=test.testsRun,all_complete=test.wasSuccessful(),output=s.getvalue()));assert test.wasSuccessful(),s.getvalue()
rules=load('results/E732/v1/compiled_inventory.json')['rules'];old=readgz('results/E732/v1/block_consistency.jsonl.gz');records=[];categories=Counter();failures=Counter();subsets=defaultdict(Counter);censors=0
for r in old:
    assert time.perf_counter()-start<600
    row={k:r[k] for k in ['case','block_ordinal','group_id','quality_stratum','source_layer_stratum','pair_ids','disposition']};row['old_disposition']=row.pop('disposition')
    if r['disposition']!='READY':row['diagnostic_status']='NOT_RUN_OLD_DISPOSITION';records.append(row);continue
    inv=source_invariants(r['words'],rules,max_nodes=10000,max_arcs=100000);row.update(diagnostic_status=inv['status'],invariants=inv,identity=r['identity'],old_actual_count=r['actual']['count'],old_source_count=r['source_only']['count'])
    if inv['status']!='EXACT':censors+=1;records.append(row);continue
    assert inv['path_count']==r['source_only']['count'];matches=int(r['actual']['count'])>0;negative=r['negative_definition']['target']
    att=attribute(inv,r['target'],negative,matches);row['attribution']=att
    pos=r['negative_definition']['position'];inside=bool(pos is not None and pos<len(inv['mandatory_first_prefix']) and att['prefix']['actual_agrees'] and att['prefix']['negative_rejected']);row['negative_mutation_inside_agreeing_prefix']=inside
    categories[att['category']]+=1
    if not r['identity'] and not matches:failures[att['category']]+=1
    membership=['ALL_READY','IDENTITY' if r['identity'] else 'CHANGED']
    if not r['identity']:membership.append('CHANGED_MATCHED' if matches else 'CHANGED_FAILED')
    for subset in membership:
        c=subsets[subset];c['blocks']+=1;c['nonempty_prefix']+=bool(inv['mandatory_first_prefix']);c['negative_prefix_rejected']+=att['prefix']['negative_rejected'];c['negative_mutation_inside_agreeing_prefix']+=inside;c['actual_prefix_disagrees']+=not att['prefix']['actual_agrees'];c['core_vacuous']+=att['actual_core']['vacuous'];c['core_absent']+=not att['actual_core']['compatible']
    records.append(row)
savegz(out/'block_invariants.jsonl.gz',records)
summary=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,fixtures=test.testsRun,source_blocks=len(old),diagnosed_blocks=sum(r['diagnostic_status']=='EXACT' for r in records),censored_blocks=censors,old_not_run=sum(r['diagnostic_status']=='NOT_RUN_OLD_DISPOSITION' for r in records),categories=dict(categories),changed_failure_categories=dict(failures),subsets={k:dict(v) for k,v in sorted(subsets.items())},P0='PENDING_INDEPENDENT_AUDIT',D1='PASS' if failures['FAIL_MANDATORY_CORE_ABSENT'] else 'FAIL',D2='PASS' if subsets['CHANGED_MATCHED']['negative_prefix_rejected'] else 'FAIL',old_predictions_or_rules_changed=False,source_counts_not_probabilities=True,seconds=time.perf_counter()-start)
dump(out/'summary.json',summary);assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<67108864;print(summary)
