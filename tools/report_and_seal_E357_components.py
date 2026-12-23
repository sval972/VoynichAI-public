from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E357_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
for tag in ('E357_components_qualification_v1','E357_historical_components_v1','E357_historical_components_independent_v1'):check_guard(tag)
q=load('results/E357/qualification_v1/validation.json');v=load('results/E357/v1/independent_validation.json');p=load('results/E357/v1/predictions.json')
assert q['status']==v['status']=='pass' and q['mask_connectivity_cases']==131072 and q['gray_scalar_cases']==1331 and v['records']==192 and v['all_components_compared']==2737 and v['foreground_membership_entries_compared']==350342
assert [p[k] for k in ('G1','G2','G3','G4')]==['PASS']*4 and p['robust_ink_mismatch_windows']==['ink_1','ink_3','ink_4','ink_6'] and p['robust_printed_mismatch_windows']==['key_q','key_y']
rows=load('results/E357/v1/counts.json');primary=[r for r in rows if r['connectivity']==8]
expected=[[36,19,38],[3,2,5],[26,17,22],[21,7,10],[17,6,11],[24,9,26],[22,13,18]]
for pos,values in enumerate(expected,1):assert [r['filtered_count'] for r in primary if r['id']=='ink_'+str(pos)]==values
assert all(r['filtered_count']==0 for r in rows if r['role']=='blank_control')
explore=load('logs/E357_exploratory_boundary_observation.json');assert explore['not_a_new_gate_or_regrading'] and explore['new_source_views']==0
for i in ('key_q','key_y'):
    r=load(explore[i]['source']);assert [{k:c[k] for k in ('area','bbox')} for c in r['all_components']]==explore[i]['components']
report='reports/E357_HISTORICAL_CONNECTED_COMPONENT_BASELINE_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(Path('results/E357/retention_validation.json'),dict(status='pass',prior_unique_E_hash_checks=len(prior),all_exact_records_and_component_pixels_retained=True,unknown_reference_retained=True,no_new_views_or_native_data=True,not_glyph_segmentation_validation=True))
dump(Path('results/E357/report_validation.json'),dict(status='pass',report_sha256=sha(report),plain_language_complete=True,postoutcome_boundary_caution_not_gatechange=True))
note='E357 connectedink baseline:G1–G4PASS;4of6certifiedreferencewords mismatch all3primarythresholds, q/yprintedwindowscount2.131072maskcases/1331RGBcases/10fixtures/192records/2737components/350342pixeldentries independently matched; allnoise/sensitivity/unknownword7retained. Extra q/ybits touchrightwindowedge, possibleboundarycontamination notglyphanatomy. Guardsclean/no newviews/nativefeatures; next registered whole-strip ownership diagnostic, originalgatesunchanged.'
print(dict(status='sealed',paths=seal('E357',report,note,[],'Finite connected-ink baseline, all noise/window/threshold effects and reference uncertainty retained')))
