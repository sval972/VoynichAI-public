from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
io.guard('OP_E1010_reading1_return_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['full_document_admitted_for_single_reading']is True;doc=io.read(io.read(a['actors'][0]['result'])['document_file']['path']);assert doc['SHA256']=='93e5f0f10af70574d264311ae82d1328573c491012f027614ca8dc3b9826c3e8'
spans=['START','BREAK'];assert all(s in doc['ASCII_document']for s in spans)
io.write('data/metadata/E1010_document_observation.json',dict(utc=io.now(),semantic_observers=1,interpretation_status='EXPLORATORY_FORMAT_OBSERVATION_ONLY',reading_return_SHA256=io.sha(io.BASE+'/reading/1/return.json'),source_document_SHA256=doc['SHA256'],plain_language_observation='The full admitted document visibly contains literal START and BREAK lines and comma-separated three-field numeric-looking lines. This describes formatting only. Column meanings, coordinate origin/scale/orientation, timing units, physical pen-up events, writer/letter identity and image alignment remain unverified. No numeric parser, trajectory interpretation, resampling or pixel decode was performed.',short_evidence_spans=spans,not_independent_annotation_or_physical_truth=True))
# Carry the already preserved root notice with this private extracted-file intake.
source='results/E1006/v1/run/A_decoded.bin';raw=io.local(source).read_bytes();assert hashlib.sha256(raw).hexdigest()=='2efb425d9850e7bce985f151dc2ee1f4485e926a3582e08fd879cd28eb0388f5'
io.write(io.BASE+'/source_notice.json',dict(source=source,source_SHA256=io.sha(source),exact_root_notice_UTF8=raw.decode('utf8'),root_notice_bytes_preserved_at_source=True,source_repository='brendenlake/omniglot',archive_specific_license_coverage='NOT_VERIFIED',notice_carried_without_ownership_or_all_file_certification=True,no_new_source_reading=True))
print('One-observer format note and exact existing root notice carried; no coordinate or pixel interpretation.')
