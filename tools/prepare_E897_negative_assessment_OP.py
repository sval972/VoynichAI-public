from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,now
from tools.E897_contract import FIELDS
windows=read('results/E897/v1/retention_audit.json')['windows']
for w in windows:assert 'Internal Error' in w['window'] and 'is not accessible via this tool.' in w['window']
write('data/metadata/E897_documentary_assessment.json',dict(utc=now(),witnesses=[dict(index=i,fields={k:dict(status='NOT_READY',anchors=['is not accessible via this tool.'])for k in FIELDS})for i in range(2)],article_content_available=[False,False],no_HTTP_status_or_access_cause_inferred=True,no_native_examples_delivered=True,no_paper_wide_method_absence_inferred=True,same_observer_documentary_reading_not_independent_expert_review=True))
print('E897 bounded error-only assessment saved; no article-level conclusions')
