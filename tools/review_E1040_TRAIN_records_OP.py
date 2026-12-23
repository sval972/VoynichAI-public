from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
a=read('results/E1039/v1/independent_audit.json');assert a['prediction_pass']is True and a['complete_ledgers_identical']is True and a['only_declared_TRAIN_projection_parsed']is True
inputs={}
for role in ['A','B']:
 v=read('results/E1039/v1/run/'+role+'.json');assert v['status']=='COMPLETE';d=v['records'];r=read(d['receipt']);assert r['status']=='COMPLETE'and r['rows']==7760 and sha(d['receipt'])==d['receipt_SHA256'];inputs[role]=dict(d,rows=r['rows'],decoded_SHA256=r['decoded_SHA256'])
assert inputs['A']['decoded_SHA256']==inputs['B']['decoded_SHA256']and inputs['A']['path_SHA256']==inputs['B']['path_SHA256']
h=inputs['A']['path_SHA256'];drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=h,PDF_pages=None),'data/metadata/E1040_TRAIN_records_history.json')
write('data/metadata/E1040_TRAIN_records_review.json',dict(utc=now(),inputs=inputs,prior_complete_TRAIN_only_parse=True,new_record_body_reads=0,new_geometry_or_human_views=0,manual_review='E1034 explicit contact definitionFalse; E1036 attribution correction; E1037opaque integrity; E1038 routing/proof/limited tst-header exposure; E1039 exact TRAIN format/matrix/duplicates, owned qualifier correction and checkpoint suffix recovery reviewed. Derived records are already exposed same-provider DEVELOPMENT, no physical writer/contact/label/calibration truth or native role. Index miss never first use/independence/pristine; unindexed/pretraining exposure unknown. No E1017repair/E1028refit/E912orE948threshold or native view rescue.',provider_test_or_raw_combined_permission=False,physical_or_native_reference_admission=False))
print('E1040 TRAIN-record identities/history reviewed from sealed receipts only; no record/geometry/human source view.')
