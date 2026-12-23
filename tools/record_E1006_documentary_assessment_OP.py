from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1006_io as io
io.guard('OP_E1006_reading_return_v1');a=io.read(io.BASE+'/independent_audit.json');d=a['projection']['document'];assert d['decoded_SHA256']=='2efb425d9850e7bce985f151dc2ee1f4485e926a3582e08fd879cd28eb0388f5'
spans=['to use, copy, modify','this permission notice','WITHOUT WARRANTY OF ANY KIND']
assert all(s in d['UTF8_document']for s in spans)
io.write(io.BASE+'/manual_assessment.json',dict(utc=io.now(),semantic_observers=1,reading_return_SHA256=io.sha(io.BASE+'/reading/return.json'),decoded_SHA256=d['decoded_SHA256'],secondary_prediction_pass=True,explicit_use_and_modification_grant_visible=True,copyright_and_permission_notice_condition_visible=True,warranty_disclaimer_visible=True,short_evidence_spans=spans,interpretation='The root document calls itself MIT and grants use/modification of software and associated documentation with notice preservation. It does not explicitly enumerate the image/stroke archives or certify ownership/third-party rights. Proceed only to separately registered opaque local background-candidate byte/format intake; preserve this notice and all rights uncertainty. No public redistribution or data/physical/native admission.',not_all_file_rights_or_legal_opinion=True,shared_provider_provenance_not_independent_truth=True,archive_specific_coverage='NOT_VERIFIED'))
print('One-observer documentary assessment recorded; no all-file rights certification.')
