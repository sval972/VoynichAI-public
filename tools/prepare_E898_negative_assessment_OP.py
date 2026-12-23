from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,now
from tools.E898_contract import FIELDS
w=read('results/E898/v1/retention_audit.json')['window'];assert 'Internal Error' in w['window'] and 'is not accessible via this tool.'in w['window']
write('data/metadata/E898_documentary_assessment.json',dict(utc=now(),article_content_available=False,fields={k:dict(status='NOT_READY',anchors=['is not accessible via this tool.'])for k in FIELDS},no_native_examples_delivered=True,no_HTTP_status_or_cause_inferred=True,no_source_wide_method_absence_inferred=True))
print('E898 error-only assessment recorded; scientific prediction unassessed')
