from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E384_preregistration.json');verify_bindings(reg['bindings'])
for t in ('E384_internal_methods_v07_build_v1','E384_internal_methods_v07_audit_v1'):check_guard(t)
v=load('results/E384/v1/validation.json');assert v['status']=='pass' and v['claims']==936 and v['inherited_claims']==746 and v['new_claims']==190 and v['figure_values']==28 and v['numeric_display_checks']==276 and v['local_link_checks']==948
assert v['original_fixture_version_gap_not_repaired'] and v['prior_fresh_defined_archive_audit']=='E383'
report='reports/E384_INTERNAL_METHODS_V07_REPORT.md';text=Path(report).read_text(encoding='utf8');assert 'audit PASS' in text and all('**'+x+'.**' in text for x in ('Question','Approach','Findings','Limitations','Next step'))
qa=load('data/metadata/E384_figure_visual_review.json');assert sha(qa['figure_path'])==qa['figure_sha256']
refresh=load('logs/E384_state_refresh_receipt.json')
for r in refresh['archives']:assert sha(r['archive'])==r['sha256']
extras=[p.as_posix() for p in Path('papers/component_cipher_controls/v0.7').rglob('*') if p.is_file()]+[r['archive'] for r in refresh['archives']]+['logs/E384_state_refresh_receipt.json']
bindings=dict(reg['bindings']);bindings['data/metadata/E384_preregistration.json']=sha('data/metadata/E384_preregistration.json')
dump(Path('results/E384/retention_validation.json'),dict(status='pass',paperclaims_and_figures_audited=True,all_prior_editions_and_state_bytes_preserved=True,internal_unsubmitted_unpublished=True,no_new_corpus_analysis_or_meanings=True,source_fixture_gap_explicit=True))
note='E384 internal methods v0.7PASS:936claims/all746 inherited definitions unchanged,28new figure values/276displays/948links/guards audited. E377false uniqueness/E378fullsixFAIL/E379conflicts/physical source limits/E355fixture-version gap/E383archive check included. Unsubmitted/unpublished,no decipherment. State refreshed with exact archives; next registered all-owned faint/detached ink policy, old failures unchanged.'
print(dict(status='sealed',paths=seal('E384',report,note,extras,'Retrospective internal methods v0.7 with preserved claim definitions and failed/unknown physical and lexical evidence',bindings)))
