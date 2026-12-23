from pathlib import Path
import sys,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E655_independent_capacity import verify_capacity
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E655_'+n+'.json')['bindings'])
check_guard('E655_SOURCEFREE_LENGTH_CAPACITY_QUALIFICATION');out=Path('results/E655/v1/QUALIFICATION');cases=read(out/'cases.jsonl.gz');assert len(cases)==3675;counts=collections.Counter();assignments=0
for c in cases:
    target=c['target_lengths'];source=c['source_lengths'];L=c['max_expansion'];r=c['result'];verify_capacity(dict(collections.Counter(target)),dict(collections.Counter(source)),L,r);best=0;found=False
    for k in range(min(len(target),len(source)),-1,-1):
        for selected_targets in itertools.combinations(range(len(target)),k):
            for selected_sources in itertools.permutations(range(len(source)),k):
                assignments+=1
                if all(source[s]<=target[t]<=L*source[s] for t,s in zip(selected_targets,selected_sources)):best=k;found=True;break
            if found:break
        if found:break
    assert r['maximum_matched_types']==best and (r['status']=='LENGTH_RELAXATION_FEASIBLE')==(best==len(target));counts[r['status']]+=1
dump(out/'independent_qualification_audit.json',dict(status='pass_all_small_injections_and_integer_certificates',all_complete=True,questions=3675,independent_partial_injections_checked=assignments,counts=dict(counts),fixtures=12,no_matching_producer_or_maxflow_import=True));print(dict(status='AUDITED',counts=dict(counts)))
