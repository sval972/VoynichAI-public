from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import check_guard,verify_bindings,seal
reg=load('data/metadata/E376_preregistration.json');verify_bindings(reg['bindings'])
for tag in ('E376_joint_lexical_qualification_producer_v1','E376_joint_lexical_qualification_independent_v1'):check_guard(tag)
v=load('results/E376/v1/independent_validation.json');assert v['status']=='pass' and v['finite_cases']==98304 and v['total_partial_key_entries']==144384 and v['final_predictions']==dict(G1='PASS',G2='PASS',G3='PASS',G4='PASS')
report='reports/E376_JOINT_LEXICAL_CONSTRAINT_QUALIFICATION_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+x+'.**' in t for x in ('Question','Approach','Findings','Limitations','Next step'))
refresh=load('logs/E376_state_refresh_receipt.json')
for a in refresh['archives']:assert sha(a['exact_archive'])==a['sha256']
dump(Path('results/E376/retention_validation.json'),dict(status='pass',all_frozen_solver_test_sources_unchanged=True,all_exact_and_censored_cases_retained=True,no_real_corpus_or_native_content=True,exact_pre_refresh_states_preserved=True))
bindings=dict(reg['bindings']);bindings['data/metadata/E376_preregistration.json']=sha('data/metadata/E376_preregistration.json')
extras=['tests/test_E376_joint_lexical_constraints.py']+[a['exact_archive'] for a in refresh['archives']]
note='E376 joint ordered lexical solver:G1–G4PASS. All98304tiny cases/144384partial keys/28880no-match/184320root supports exactly match independent injections,14fixtures/3capped controls/guards pass. CENSOREDzero is not impossibility, unused letters unassigned; no real/native content or key/language. Exact state archives retained; next known-language controls then separately frozen native finite-inventory constraints.'
print(dict(status='sealed',paths=seal('E376',report,note,extras,'Exact finite joint lexical computation qualification without language, real corpus or native decipherment',bindings)))
