from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import seal
reg=load('data/metadata/E354_preregistration.json');freeze=load('data/metadata/E354_physical_observation_freeze.json')
for r in (reg,freeze):
    for p,h in r['bindings'].items():assert sha(p)==h,p
obs=load('data/metadata/E354_keyed_physical_observations_v1.json');key=load(obs['key_source']);groups=obs['groups']
assert obs['source_crop_sha256']==sha(obs['source_crop']) and [g['raw_box'] for g in groups]==reg['fixed_group_boxes']
assert [g['position'] for g in groups]==list(range(1,8)) and all(g['mark_ledger'] and g['uncertainty'] and g['below_row_mark_role'] for g in groups)
assert all(set(g['supported_key_motif_labels'])<=set(key['printed_labels_left_to_right']) for g in groups)
support=[g['position'] for g in groups if g['supported_key_motif_labels']];assert support==[1,3,4,5,6]
assert all(not g['complete_partition_certified'] for g in groups) and obs['complete_glyph_unit_count'] is None and obs['complete_annotation_variants'] is None
with Image.open(obs['source_crop']) as im:assert list(im.size)==obs['crop_size']==[2316,726]
assert obs['crop_views']==1 and obs['cached_key_page_views']==0 and obs['no_word_compatibility_computed_before_freeze']
O=Path('results/E354');assert not O.exists();O.mkdir()
dump(O/'readiness_predictions.json',dict(G1='PASS',G2='PASS' if len(support)>=reg['minimum_partial_support_groups'] else 'FAIL',G3='FAIL',G4='NOT_RUN',supported_groups=support,complete_partition_groups=0,unit_count=None,variant_count=None,no_compatible_map_count=True,no_Voynich_decipherment=True))
dump(O/'exposure_ledger.json',dict(cached_crop_views=1,cached_key_views=0,new_downloads=0,new_Voynich_or_manuscript_page=0,primed_single_observer=True,other_crop_rows_incidental_not_features=True,old_supplied_words_unchanged=True))
report='reports/E354_HISTORICAL_SUPPLIED_KEY_TRANSFER_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),all7groups_and_unknowns_retained=True,supported_label_membership_verified=True,not_independent_visual_replication=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,no_mapping_code_or_scientific_accuracy_claim=True))
note='E354 supplied historical key transfer:G1PASS/G2PASS/G3FAIL/G4NOT_RUN.5of7groups contain supported local motif resemblance, all7physical partitions/markroles incomplete; firstgroup7plausiblemotifs versusold6 and enlargedinitial prompt referenceaudit, no replacementreading.1cachedwholecropview/0keyviews/no newsource or nativefeatures; unknown counts and all prior outcomes preserved. Next independent audit of supplied Schulte reference span.'
print(dict(status='sealed',paths=seal('E354',report,note,[],'Primed supplied-key local morphology transfer, incomplete physical units and reference uncertainty retained')))
