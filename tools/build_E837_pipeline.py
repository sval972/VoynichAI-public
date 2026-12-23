"""Derive the fixed one-request transport scaffold; preserve E836 unchanged."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['E836_io.py','E836_preflight.py','run_E836.py','run_E836_network_authorized.py','audit_E836.py','qualify_E836.py','run_E836_final.py']:
 s=(R/'tools'/name).read_text().replace('E836','E837').replace('VoynichAI bounded public record metadata research','VoynichAI bounded morphology PDF acquisition').replace('application/json, text/json','application/pdf').replace('producer_parse_performed','producer_admission_performed').replace('no_JSON_or_document_parse','no_PDF_or_document_parse').replace('METADATA_CHECKED','PDF_ENTITY_CHECKED').replace('one public record metadata GET, zero files/followups','one exact represented public PDF GET, no page reading or followups').replace('file_download_or_contact_authorized_by_this_record=False','page_read_or_contact_authorized_by_this_record=False').replace("not permission['file_download_or_contact_authorized_by_this_record']","not permission['page_read_or_contact_authorized_by_this_record']").replace('no_document_file_or_native_body_request=True','no_document_read_or_native_body_request=True')
 if name=='audit_E836.py':
  s=s.replace("s['followups']==s['file_requests']==s['native_or_protected_body_requests']==s['image_views']==0","s['followups']==s['native_or_protected_body_requests']==s['image_views']==0 and s['file_requests']==1")
  s=s.replace('EXPECTED,entity_ready,analyze,plan','EXPECTED,entity_ready,analyze,plan')
 if name=='run_E836.py':s=s.replace('file_requests=0','file_requests=1')
 with (R/'tools'/name.replace('E836','E837')).open('x',encoding='utf8') as f:f.write(s)
print('E837 transport scaffold derived; no execution or request.')
