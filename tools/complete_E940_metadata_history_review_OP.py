from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
a=read('data/metadata/E083_acquisition.json')
def walk(value):
 if type(value)is dict:
  if value.get('url')=='https://dblp.org/db/conf/icdar/hip2021.html':yield value
  for v in value.values():yield from walk(v)
 elif type(value)is list:
  for v in value:yield from walk(v)
rows=list(walk(a));assert len(rows)==1;r=rows[0];assert r['body']['bytes']==7441 and r['body']['sha256']=='bed63ecab2f60b9f9a5b5c0c090c8b47728283dd4c54d0bcf2d3f3d4a2fc2425'
write('data/metadata/E940_metadata_history_review.json',dict(utc=now(),manual_metadata_namespace_scan_found_prior_E083=True,prior_acquisition_metadata='data/metadata/E083_acquisition.json',prior_acquisition_metadata_SHA256=sha('data/metadata/E083_acquisition.json'),prior_URL=r['url'],prior_body_record=r['body'],prior_response_record=r['response'],prior_time=r['finished_utc'],prior_source_context='E083BiblIA/HIP2021documentarycatalogue, notthis2016APIquery orinktruth',reviewed_report='reports/E083_HISTORICAL_READINESS_REPORT.md',reviewed_report_SHA256=sha('reports/E083_HISTORICAL_READINESS_REPORT.md'),old_complete_candidates_historical_terminal_readiness_FAIL_preserved=True,old_body_not_reopened_or_reparsed=True,same_namespace_prioruse_not_independent_or_pristine=True,new_API_availability_and_execution_context_not_proven_by_old_response=True,no_new_source_request_or_image=True))
print('E940manualmetadata review records priorE083DBLPnamespace use; oldbody not reopened.')
