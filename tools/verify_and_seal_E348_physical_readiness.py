from pathlib import Path
import sys,math
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal

reg=load('data/metadata/E348_preregistration.json'); freeze=load('data/metadata/E348_inventory_freeze_v1.json')
for record in (reg,freeze):
    for p,h in record['bindings'].items(): assert sha(p)==h,p
check_guard('E348_fixed_crop_v1')
inventory=load('data/metadata/E348_physical_inventory_v1.json'); crop=load('results/E348/inspection/crop_receipt.json')
assert sha(inventory['source'])==inventory['source_sha256']==crop['source_sha256']
assert sha(inventory['inspection_crop'])==inventory['inspection_crop_sha256']==crop['target_sha256']
with Image.open(crop['source']) as source, Image.open(crop['target']) as region:
    w,h=source.size; x0,y0,x1,y1=reg['crop_normalized']; box=[math.floor(w*x0),math.floor(h*y0),math.ceil(w*x1),math.ceil(h*y1)]
    assert list(source.size)==crop['source_size'] and box==crop['box'] and region.size==(box[2]-box[0],box[3]-box[1])
    assert source.crop(tuple(box)).tobytes()==region.tobytes()
groups=inventory['proposed_seven_gap_groups_not_certified_lexical_words']; assert [g['position'] for g in groups]==list(range(1,8))
for g in groups:
    assert not g['complete_segmentation_certified'] and g['uncertainty']
    a,b,c,d=g['raw_box']; assert box[0]<=a<c<=box[2] and box[1]<=b<d<=box[3]
assert inventory['status']=='physical_support_incomplete' and all(inventory[k] is None for k in ('complete_glyph_slot_count','uncertain_slot_count','complete_annotation_variants'))
assert inventory['all_unresolved_groups_retained'] and inventory['missing_complete_partition_is_not_zero_variants'] and inventory['no_fit_or_score_or_mapping_computed'] and inventory['no_native_data_access']
assert len(inventory['neutral_provisional_shapes'])==6 and inventory['crop_contains_complete_first_sign_row']
O=Path('results/E348'); assert not (O/'readiness_gates.json').exists()
dump(O/'readiness_gates.json',dict(status='physical_readiness_FAIL_mapping_NOT_RUN',gates=dict(G1='PASS',G2='FAIL',G3='NOT_RUN',G4='NOT_RUN'),original_gap_groups_retained=7,provisional_shape_descriptions=6,complete_slot_count=None,complete_variants=None,not_zero_mapping_solutions=True,no_fit_or_accuracy_claim=True,not_independent_palaeography=True))
report='reports/E348_HISTORICAL_PHYSICAL_UNIT_READINESS_REPORT.md'; text=Path(report).read_text(encoding='utf-8')
assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks(); dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),exact_crop_pixels_verified=True,frozen_raw_bindings_verified=True,all_partial_groups_retained=True,not_interpretation_or_mapping_replication=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,failed_readiness_and_unexecuted_mapping_explicit=True))
note='E348 exposed historical paired-glyph inventory physicalreadinessFAIL:G1PASS/G2FAIL/G3NOT_RUN/G4NOT_RUN. Fixedcomplete-rowcrop retained with7provisionalgapgroups/6shape descriptions; complete unit partition/equality/variantcount unknown, notzero compatiblemaps. No invented slots, source replacement, mapping accuracy or Voynich reading. Retention/croppixels/guardPASS; independent physical/semantic constraints and boundary uncertainty next.'
print(dict(status='sealed',paths=seal('E348',report,note,[],'Exposed supplied-plaintext historical physical unit readiness; no mapping arithmetic or decipherment')))
