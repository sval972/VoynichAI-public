from pathlib import Path
import sys,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E659_independent_lengths import verify_matching,verify_coverage
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E659_'+n+'.json')['bindings'])
check_guard('E659_DIRECTION_LENGTH_QUALIFICATION')
rows=read('results/E659/v1/QUALIFICATION/cases.jsonl.gz');seen=set();checks=0
for c in rows:
    ts=c['target_lengths'];ss=c['source_lengths'];L=c['L'];k=(tuple(ts),tuple(ss),L);assert k not in seen;seen.add(k);th=dict(collections.Counter(ts));sh=dict(collections.Counter(ss))
    for field,direction in [('encoder','PLAIN_TO_NATIVE'),('decoder_UD','NATIVE_TO_PLAIN_WITH_UD')]:
        r=c[field];verify_matching(th,sh,L,direction,r);best=0;found=False
        for n in range(min(len(ts),len(ss)),-1,-1):
            for ti in itertools.combinations(range(len(ts)),n):
                for si in itertools.permutations(range(len(ss)),n):
                    checks+=1
                    ok=all((ss[j]<=ts[i]<=L*ss[j] if direction=='PLAIN_TO_NATIVE' else ts[i]<=ss[j]<=L*ts[i]) for i,j in zip(ti,si))
                    if ok:best=n;found=True;break
                if found:break
            if found:break
        assert r['maximum_matched_types']==best
    verify_coverage(th,sh,L,c['decoder_collisions'])
    assert (c['decoder_UD']['status']!='LENGTH_RELAXATION_FEASIBLE') or c['decoder_collisions']['status']=='LENGTH_COVERAGE_PASSED'
    if L==1:assert c['encoder']['maximum_matched_types']==c['decoder_UD']['maximum_matched_types']
ms=[tuple(v) for n in range(5) for v in itertools.combinations_with_replacement([1,2,3],n)]
assert seen=={(a,b,L) for a in ms for b in ms for L in [1,2,4]}
dump(Path('results/E659/v1/QUALIFICATION/independent_qualification_audit.json'),dict(all_complete=True,status='pass_both_matching_directions_and_collision_coverage',fixtures=12,matching_questions=7350,coverage_questions=3675,independent_assignments_checked=checks,no_flow_producer_import=True));print(dict(matching_questions=7350,coverage_questions=3675))

