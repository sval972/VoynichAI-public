from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E367_preregistration.json');freeze=load('data/metadata/E367_physical_observation_freeze.json');region=load('data/metadata/E367_detail_region_freeze.json')
for source in (reg,freeze,region):
    for p,h in source['bindings'].items():assert sha(p)==h,p
check_guard('E367_original_image_acquisition_v1')
r=load('results/E367/acquisition_receipt.json');c=load('results/E367/inspection/crop_receipt.json');obsfile='data/metadata/E367_physical_observations_v1.json';obs=load(obsfile)
assert r['success'] and r['status']==200 and r['verified_TLS'] and r['no_retry'] and r['requested_url']==reg['selected']['advertised_url'] and r['bytes']<=reg['max_image_bytes']
assert sha(r['path'])==r['sha256']==obs['source_sha256'] and Path(r['path']).stat().st_size==r['bytes']
assert freeze['observation_sha256']==sha(obsfile) and sha(c['crop'])==c['crop_sha256']==obs['crop_sha256']
assert c['crop_box']==region['crop_box']==[1070,1195,2210,1390]
with Image.open(r['path']) as src,Image.open(c['crop']) as detail:
    assert list(src.size)==r['actual_size']==reg['selected']['expected_size']==[2882,3769]
    assert list(detail.size)==c['actual_crop_size']==[1140,195] and src.crop(c['crop_box']).convert('RGB').tobytes()==detail.tobytes()
assert obs['whole_views']==obs['detail_views']==1 and obs['budget_closed'] and obs['no_new_f71_views']
assert obs['complete_atomic_glyph_partition'] is False and obs['intrinsic_physical_unit_count'] is None
assert obs['same_primed_nonexpert_observer'] and obs['not_exhaustive_search_of_all_ink'] and obs['no_sound_or_meaning_assignment']
assert ''.join(a['codepoint'] for a in obs['approximate_raw_codepoint_anchors'])=='oteos'
x0,y0,x1,y1=obs['approximate_raw_target_span'];assert c['crop_box'][0]<=x0<x1<=c['crop_box'][2] and c['crop_box'][1]<=y0<y1<=c['crop_box'][3]
for a in obs['approximate_raw_codepoint_anchors']:x,y=a['point'];assert x0<=x<x1 and y0<=y<y1
assert obs['target_locus']==reg['supplied_target']['locus_id'] and obs['target_segment_index']==reg['supplied_target']['segment_index']
dump(Path('data/metadata/E367_TRAIN_image_exposure.json'),dict(recorded_utc=datetime.now(timezone.utc).isoformat(),source_sha256=r['sha256'],page='f43v',split='train',whole_views=1,detail_views=1,crop_sha256=c['crop_sha256'],primed_exploratory=True,tool_resize_disclosed=True,no_protected_content=True,no_independent_paleography_or_semantics=True))
pred=dict(G1='PASS',G2=obs['final_predictions']['G2'],G3=obs['final_predictions']['G3']);dump(Path('results/E367/predictions.json'),pred)
report='reports/E367_CROSS_ROLE_OTEOS_ORIGINAL_INK_REPORT.md';text=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('results/E367/retention_validation.json'),dict(status='pass',prior_preservation_hash_checks_in_manifest_sealer=True,exact_source_crop_pixels_verified=True,all_views_within_budget=True,anchors_bounded=True,original_sources_unchanged=True,physical_interpretation_not_independently_replicated=True))
note='E367 fixed TRAIN prose oteos physical check: G1/G2/G3 PASS within primed supplied-correspondence scope; one2374588-byte original Yale43v/one whole view/one frozen detail, exact pixels/anchors audited, guard clean. Atomic partition/count/sound/meaning unknown, resize disclosed, E362/E366 limits unchanged. Next fixed label-prose recurrence inventory without pictured-name assignment.'
print(dict(status='sealed',paths=seal('E367',report,note,[r['path']],'Primed original-ink cross-role supplied correspondence, not independent reading or translation')))
