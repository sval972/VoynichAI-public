from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E839_io_v2 as io
from tools.E839_contract_v2 import observation
v=json.load(sys.stdin);i=v.pop('PDF_page');stem=io.BASE+f'/observations/{i:02}'
a=io.read(stem+'_view_intent.json');assert io.sha(a['path'])==a['sha256']
o=dict(**{k:a[k] for k in ['PDF_page','path','sha256','pixels']},**v,utc=io.now(),single_full_page_view_attested=True,tool_operation='view_image original',single_observer_semantic_reading_not_external_review=True)
assert observation(o,a);io.write(stem+'_observation.json',o)
if o['view_status']!='COMPLETE':io.write(io.BASE+'/observations/stop.json',dict(utc=io.now(),reason='INCOMPLETE_VIEW_NO_RETRY',last_PDF_page=i))
print(json.dumps(dict(recorded=i,status=o['view_status'])))
