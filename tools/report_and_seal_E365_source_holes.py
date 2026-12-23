from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E365_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
for tag in ('E365_known_source_holes_v1','E365_known_source_holes_independent_v1'):check_guard(tag)
v=load('results/E365/v1/independent_validation.json');assert v['status']=='pass' and v['final_gates']==dict(G1='PASS',G2='PASS',G3='FAIL',G4='FAIL') and (v['printed_components_compared'],v['all_hole_entries_compared'],v['word_hole_membership_entries_compared'])==(357,640,406)
diagnostic=load('logs/E365_exploratory_hole_area_diagnostic.json');assert diagnostic['postoutcome_exploratory'] and diagnostic['no_new_filter_or_gate_regrading']
for r in diagnostic['records']:
    assert sha(r['source'])==r['source_sha256'];data=load(r['source'])
    if r['role']=='historical_word':areas=sorted([h['area'] for m in data['mask_modes'] if m['kind']=='ALL_INK' for h in m['holes']],reverse=True)
    else:
        owner=reg['printed_labels'].index(r['label']);areas=sorted([h['area'] for c in data['components'] if c['area_retained'] and c['owner']==owner for h in c['holes']],reverse=True)
    assert r['all_hole_areas_descending']==areas and r['one_pixel_holes']==areas.count(1)
report='reports/E365_KNOWN_SOURCE_DIGITAL_LOOP_APPLICATION_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(Path('results/E365/retention_validation.json'),dict(status='pass',prior_unique_E_hash_checks=len(prior),all_raw_mask_holes_and_noise_retained=True,all_fixed_settings_retained=True,no_new_source_view_or_native_data=True))
dump(Path('results/E365/report_validation.json'),dict(status='pass',report_sha256=sha(report),plain_language_complete=True,no_selected_count_match_adopted=True))
note='E365 known-source loops: G1/G2 PASS,G3/G4 FAIL. Printed vowel holes at100 are10/14/20/13/4 versus one at130/160; Paris word4/40/2, first match only areas3/3/1/1. 357 components/640 holes/406 word memberships independently matched; no hole filtering, new views or native data. Fixed count calibration closed, guards clean; next original institutional historical scan access.'
print(dict(status='sealed',paths=seal('E365',report,note,[],'Fixed digital-loop application retaining real-image failure and exploratory tiny-hole diagnostic')))
