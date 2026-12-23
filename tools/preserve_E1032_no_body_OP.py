from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
packet='results/E1032/v1/raw/packet.json';seal='results/E1032/report_artifact_manifest.json';p=read(packet);m=read(seal);assert sha(packet)==m['hashes'][packet] and p['source_status']=='HEADER_REFUSAL' and p['header_gate']['reason']=='MISSING_CONTENT_TYPE' and p['response_status']==200 and all(type(p[k])is int and p[k]==0 for k in ['entity_read_calls','explicit_observed_body_bytes','entity_retained_bytes'])
body='results/E1032/v1/raw/retained_entity.bin';assert not(R/body).exists() and p['body_file_created']is p['body_complete']is p['body_EOF']is False and p['entity_SHA256']is None
report='reports/E1032_UCI_OPAQUE_BUNDLE_DIRECTORY_REPORT.md';assert sha(report)==m['hashes'][report]
write('data/metadata/E1032_no_body_preservation_note.json',dict(utc=now(),packet=packet,packet_SHA256=sha(packet),source_status=p['source_status'],logical_open_calls=p['logical_open_calls'],entity_read_calls=0,entity_retained_bytes=0,original_missing_entity_path=body,not_a_missing_promised_body_or_P0_partial=True,no_body_backfill_permitted=True,original_report=report,original_report_SHA256=sha(report),original_report_seal=seal,original_report_seal_SHA256=sha(seal),addendum='reports/E1032_HEADER_REFUSAL_PLAIN_LANGUAGE_ADDENDUM.md',addendum_SHA256=sha('reports/E1032_HEADER_REFUSAL_PLAIN_LANGUAGE_ADDENDUM.md')))
print('E1032 original header-refusal/body absence preserved; original report/seal unchanged, no source replay or body backfill.')
