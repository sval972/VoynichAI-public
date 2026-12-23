from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E573_preregistration.json','data/metadata/E573_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E573_FINITE_CYLINDER_UNION_CONTROLS');out=Path('results/E573/v1');tiny=load(out/'tiny_matrix.json');units=tiny['units'];values=tiny['values'];full=[dict(zip(units,v)) for v in itertools.permutations(values,3)]
def matches(key,pairs):return all(key[u]==v for u,v in pairs)
tiny_witnesses=0
for row in tiny['rows']:
    source=tiny['partial_maps'][row['source_index']];targets=tiny['target_covers'][row['target_index']];missing=[k for k in full if matches(k,source) and not any(matches(k,t) for t in targets)];r=row['result'];assert r['status']==('NOT_COVERED' if missing else 'COVERED')
    if missing:
        witness=dict(r['counterexample']);assert witness in missing and len(witness)==3;tiny_witnesses+=1
    else:assert r['counterexample'] is None
left={r['case_id']:[f['bindings'] for f in r['result']['families']] for path in load('results/E571/v1/summary.json')['case_batches'] for r in load(path)};right={r['case_id']:r['result']['keys'] for path in load('results/E570/v1/summary.json')['case_batches'] for r in load(path)};full=[dict(zip(units,v)) for v in itertools.permutations(['0','1','00','01','10','11'],3)];summary=load(out/'summary.json');assert summary['status']=='COMPLETE' and summary['tiny_censored']==0;ids=[];inclusions=0
for path in summary['case_batches']:
    for row in load(path):
        case=row['case_id'];ids.append(case);r=row['result'];assert r['status']=='EQUAL';expected=[('LEFT_IN_RIGHT',i) for i in range(len(left[case]))]+[('RIGHT_IN_LEFT',i) for i in range(len(right[case]))];assert [(c['direction'],c['cylinder_index']) for c in r['checks']]==expected
        for c in r['checks']:
            source,targets=(left[case],right[case]) if c['direction']=='LEFT_IN_RIGHT' else (right[case],left[case]);pairs=source[c['cylinder_index']];assert c['result']['status']=='COVERED' and c['result']['counterexample'] is None;assert all(any(matches(k,t) for t in targets) for k in full if matches(k,pairs));inclusions+=1
assert ids==list(range(1536)) and len(tiny['rows'])==1168 and 'Ran 14 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8')
dump(out/'independent_cover_audit.json',dict(status='pass_common_domain_cylinder_union_oracle',P1=True,P2=True,P3=True,P4=True,tiny_decisions=1168,tiny_uncovered_witnesses=tiny_witnesses,family_union_comparisons=1536,individual_inclusions=inclusions,independent_literal_full_assignment_membership=True,no_production_cover_family_or_equation_solver_import=True,no_native_claim=True));print(load(out/'independent_cover_audit.json'))
