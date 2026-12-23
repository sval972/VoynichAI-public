from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import seal
reg=load('data/metadata/E353_preregistration.json'); freeze=load('data/metadata/E353_observation_freeze_v1.json')
for record in (reg,freeze):
    for p,h in record['bindings'].items(): assert sha(p)==h,p
pairs=load('results/E352/v1/paired_label_ledger.json'); candidates=[p for p in pairs if p['page']=='f71r' and p['both_plain'] and p['plain_equal']]; selected=min(candidates,key=lambda p:int(p['locus_id'].split('.')[1])); assert selected==reg['selected_pair'] and selected['locus_id']=='f71r.2'
notes=load('data/metadata/E353_physical_observations_v1.json'); assert sha(notes['source'])==notes['source_sha256'] and notes['view_count']==reg['whole_single_original_display_limit']==1
with Image.open(notes['source']) as im: assert list(im.size)==notes['raw_dimensions']==[2793,3762]
assert len(notes['candidate_spans'])==3<=reg['candidate_span_limit']
for c in notes['candidate_spans']:
    a,b,cx,d=c['raw_box']; assert 0<=a<cx<=2793 and 0<=b<d<=3762 and c['uncertainties'] and c['box_approximate_not_mask']
assert not any(notes[k] for k in ('full_complete_glyph_sequence_certified','unique_target_span_certified','unique_depicted_element_association_certified'))
assert notes['no_targeted_crop_rotation_or_second_view'] and notes['no_unrelated_native_strings_transcribed'] and notes['no_source_comment_used_as_image_truth']
O=Path('results/E353'); assert not O.exists(); O.mkdir()
dump(O/'readiness_gates.json',dict(gates=dict(G1='PASS',G2='UNKNOWN',G3='UNKNOWN'),target='f71r.2',candidate_spans=3,physical_and_semantic_readiness=False,unique_target_not_certified=True,not_absence_of_target=True))
report='reports/E353_TRAIN_PHYSICAL_LABEL_ALIGNMENT_REPORT.md'; text=Path(report).read_text(encoding='utf-8')
assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks(); dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),mechanical_selection_replayed=True,source_pixels_unchanged=True,coarse_bounds_verified=True,visual_interpretation_not_independently_replicated=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,unknowns_retained=True))
note='E353 mechanical f71r.2 two-token physicalpilot:G1PASS/G2UNKNOWN/G3UNKNOWN. One registered originalTRAINpage view; plausible outer figure/star inscription plus competing location roles frozen. Completeglyph sequence/unique span/element association uncertified; clock comment notcoordinate truth, no wordmeaning. Raw source/selection/geometry auditPASS, no crop/rotation/targetreplacement/protectedfeature.'
print(dict(status='sealed',paths=seal('E353',report,note,[],'Primed TRAIN physical label-location pilot with unresolved glyph and object binding')))
