from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/E1031_lifecycle.py';h=sha(old);s=(R/old).read_text();s=s[:s.index('\ndef close():')].replace('E1031','E1032').replace('one exact UCI page/static bundle locator; raw HTML/header/error/unselected links human-closed.','one exact opaque UCI bundle/directory; all member bodies DEFAULT_CLOSED.').replace('A static locator is not acquired data, physical reference, rights, TRAIN/native or decipherment admission.','Directory agreement is not payload integrity, format/physical/rights/TRAIN/native or decipherment admission.').replace('raw_HTML_headers_errors_unselected_links_human_closed','all_member_bodies_human_and_machine_DEFAULT_CLOSED').replace('raw source view','member body view').replace('capture/collectors/selectors/config/runtime','opaque capture/directory readers/config/runtime').replace('actual page GET','actual opaque bundle GET').replace('exclusive page GET','exclusive opaque bundle GET').replace('authored static locator aggregate','authored opaque-directory aggregate')
needle=' io.original();assert not';assert needle in s;s=s.replace(needle," d=io.read(io.BASE+'/directory_qualification.json');assert d['status']=='PASS';io.guard('OP_E1032_directory_qualification_v1')\n for p,h in d['bindings'].items():assert io.sha(p)==h\n io.original();assert not",1)
ast.parse(s)
with(R/'tools/E1032_lifecycle.py').open('x',encoding='utf8',newline='\n')as f:f.write(s)
oldauth='tools/authorize_E1031_call.py';ha=sha(oldauth);s=(R/oldauth).read_text().replace('E1031','E1032').replace('no_redirect_retry_or_linked_resource','no_redirect_retry_or_member_access').replace('exclusive exact page GET','exclusive exact opaque bundle GET')
with(R/'tools/authorize_E1032_call.py').open('x',encoding='utf8',newline='\n')as f:f.write(s)
for filename,function in [('freeze_E1032.py','freeze'),('issue_E1032_launch.py','launch'),('prepare_E1032_reading.py','prepare'),('record_E1032_reading.py','record'),('close_E1032.py','close')]:
 text="from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1032_lifecycle import "+function+'\n'+function+'()\n'
 with(R/'tools'/filename).open('x',encoding='utf8',newline='\n')as f:f.write(text)
assert sha(old)==h and sha(oldauth)==ha;write('data/metadata/E1032_lifecycle_preparation.json',dict(utc=now(),old_sources_unchanged={old:h,oldauth:ha},new_prefix_SHA256=sha('tools/E1032_lifecycle.py'),scientific_closure_not_copied=True,no_actual_bundle_request=True));print('E1032 operational lifecycle prepared, originals unchanged; scientific closure separate, no actual bundle request.')
