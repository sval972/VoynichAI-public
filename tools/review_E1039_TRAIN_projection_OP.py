from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
a=read('results/E1038/v1/independent_audit.json');assert a['prediction_pass']is True and a['all_selected_TRAIN_bytes_identical']is True and a['test_characters_and_bodies_NOT_DECODED']is True
inputs={}
for role in ['A','B']:
 v=read('results/E1038/v1/run/'+role+'.json');d=v['selected'];assert v['projection']['trn_records']==7760;inputs[role]=d
assert inputs['A']['SHA256']==inputs['B']['SHA256']and inputs['A']['bytes']==inputs['B']['bytes']
h=inputs['A']['SHA256'];drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=h,PDF_pages=None),'data/metadata/E1039_TRAIN_projection_history.json')
write('data/metadata/E1039_TRAIN_projection_review.json',dict(utc=now(),inputs=inputs,prior_completed_limited_routing=True,role='SOURCE_DECLARED_TRAIN_OFFSET_LINKED_BYTES_NOT_YET_PARSED',source_member_body_reads=0,projection_body_reads=0,human_source_views=0,manual_review='E1034 documentary format and limits; E1035/36 source chain; E1036 attribution correction; E1037 opaque integrity; E1038 full routing/proof/projection/exposure entries reviewed. TRAIN projection excludes all tst lines and comments/blanks. Both copies already same-provider development exposure, not independent/pretraining-free/native/physical truth. History miss not first use; unindexed exposure unknown.',provider_test_character_or_body_permission=False,raw_combined_member_not_a_parser_input=True,E1034_contact_false_unchanged=True))
print('E1039 exact TRAIN projection identity/history reviewed from sealed routing metadata; no body read or parsing.')
