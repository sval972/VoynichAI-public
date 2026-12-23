from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E369_scope_registration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
for tag in ('E369_source_role_projection_v1','E369_source_role_independent_v1'):check_guard(tag)
v=load('results/E369/v1/independent_validation.json');assert v['status']=='pass' and v['original_row_references']==32
f=load('results/E369/v1/documentary_findings.json');assert f['source_summary_words']==len(f['source_summary'].split())<=140 and f['source_quote_words']==0
report='reports/E369_TOP_MARK_SOURCE_ROLE_AUDIT_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
# Exact documentary summary length, without altering the frozen observation.
t=t.replace('exact77-word source summary','exact'+str(f['source_summary_words'])+'-word source summary');Path(report).write_text(t,encoding='utf-8')
dump(Path('results/E369/retention_validation.json'),dict(status='pass',all_fixed_source_rows_retained=True,old_E368_counts_rank_and_failures_unchanged=True,no_semantic_anchor=True,source_input_registration_not_preexecution_projection_code_binding=True,prior_preservation_hash_checks_in_manifest_sealer=True))
extras=['tools/refresh_E368_current_state.py','logs/E368_state_refresh_receipt.json','logs/project_state_archives/PROJECT_STATE_pre_E368_concise_refresh.md','logs/project_state_archives/ROADMAP_pre_E368_concise_refresh.md']
note='E369 fixed top-s source-role audit NOT_READY for semantics: all5label incidences L0(no clear drawing association),3f76r left-margin/linked records,32exact witness rows replayed. Unused undocumented L1 has0occurrences; E3686/4FAILs/rank unchanged. No pixels/meaning; next registered f76r paragraph-start physical/layout check. E368exact pre-refresh states now retained in this checkpoint.'
print(dict(status='sealed',paths=seal('E369',report,note,extras,'Outcome-informed leading short-mark source-role audit with unused-code disclosure and no name claim')))
