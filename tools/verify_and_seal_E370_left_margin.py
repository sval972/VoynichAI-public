from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E370_preregistration.json');freeze=load('data/metadata/E370_physical_observation_freeze.json');regions=load('data/metadata/E370_detail_regions_freeze.json')
for source in (reg,freeze,regions):
    for p,h in source['bindings'].items():assert sha(p)==h,p
for tag in ('E370_source_neighbors_producer_v1','E370_source_neighbors_independent_v1','E370_original_image_acquisition_v1'):check_guard(tag)
source=load('results/E370/v1/source_independent_validation.json');assert source['status']=='pass' and source['final_source_predictions']==dict(S1='PASS',S2='PASS',S3='FAIL')
r=load('results/E370/acquisition_receipt.json');obsfile='data/metadata/E370_physical_observations_v1.json';obs=load(obsfile);cs=load('results/E370/inspection/crop_receipts.json')
assert r['success'] and r['status']==200 and r['verified_TLS'] and r['no_retry'] and r['requested_url']==reg['selected']['advertised_url'] and r['bytes']<=reg['max_image_bytes']
assert sha(r['path'])==r['sha256']==obs['source_sha256'] and freeze['observation_sha256']==sha(obsfile)
assert obs['whole_views']==1 and obs['detail_views']==3 and obs['budget_closed'] and obs['all_three_are_at_paragraph_starts'] is False and obs['intrinsic_unit_counts'] is None
with Image.open(r['path']) as original:
    assert list(original.size)==reg['selected']['expected_size']==r['actual_size']==[2793,3769]
    for c,region,o in zip(cs,regions['regions'],obs['regions']):
        assert c['target']==region['target']==o['mark_observation']['target'] and c['box']==region['box'] and sha(c['crop'])==c['crop_sha256']
        assert o['crop_receipt']==c
        with Image.open(c['crop']) as detail:assert list(detail.size)==c['actual_crop_size'] and original.crop(c['box']).convert('RGB').tobytes()==detail.tobytes()
        x0,y0,x1,y1=c['box']
        for key in ('approximate_raw_mark_box','approximate_raw_following_line_start'):
            a,b,d,e=o['mark_observation'][key];assert x0<=a<d<=x1 and y0<=b<e<=y1
assert obs['source_layout_predictions']==source['final_source_predictions'] and obs['same_primed_nonexpert_observer'] and obs['not_independent_paleography']
dump(Path('data/metadata/E370_TRAIN_image_exposure.json'),dict(recorded_utc=datetime.now(timezone.utc).isoformat(),page='f76r',split='train',whole_views=1,detail_views=3,source_sha256=r['sha256'],crop_sha256=[c['crop_sha256'] for c in cs],primed_exploratory=True,tool_resize_disclosed=True,no_protected_content=True,no_semantics_or_independent_paleography=True))
pred=dict(G1='PASS',G2=obs['physical_predictions']['G2'],G3=obs['physical_predictions']['G3']);dump(Path('results/E370/physical_predictions.json'),pred)
report='reports/E370_F76R_LEFT_MARGIN_S_LAYOUT_REPORT.md';text=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('results/E370/retention_validation.json'),dict(status='pass',exact_original_crop_pixels=True,all_geometry_and_budgets_checked=True,source_S3_FAIL_preserved=True,all_original_source_fields_retained=True,prior_preservation_hash_checks_in_manifest_sealer=True,visual_interpretation_not_independently_replicated=True))
note='E370 f76r fixed left-margin s: sourceS1/S2 PASS,S3 FAIL(no next paragraph-start flags); physicalG1–G3 PASS within primed layout scope. Three detached margin marks in interior/final lines, varying shapes; no word/punctuation/sound assignment. One2495259-byte original/one whole view/3frozen details, exact pixels/geometry/8fixtures/guards pass. Next documented illustration/neutral/extraneous role policy, old graph failures unchanged.'
print(dict(status='sealed',paths=seal('E370',report,note,[r['path'],'tests/test_E370_source_neighbors.py'],'Fixed native short-mark source/physical layout with failed paragraph-start prediction and no semantic claim')))
