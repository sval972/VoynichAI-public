from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E812_io as io
from tools.E812_contract import annotation,readiness
x=json.load(sys.stdin);assert x.pop('PDF_page')==13;r=io.read(io.BASE+'/observations/13_view_intent.json');assert io.sha(r['path'])==r['sha256']
o=dict(**{k:r[k] for k in ['PDF_page','path','sha256','pixels']},**x,utc=io.now(),repeated_known_development=True,single_view_attested=True,tool='view_image original',single_semantic_observer=True);assert annotation(o,r);io.write(io.BASE+'/observations/13_observation.json',o)
if o['view_status']!='COMPLETE':io.write(io.BASE+'/observations/stop.json',dict(utc=io.now(),last_PDF_page=13,reason='INCOMPLETE_NO_RETRY'))
io.write(io.BASE+'/observations/role_decision.json',dict(utc=io.now(),P1=readiness(o,r),numerical_measurement_run=False,role_hints_not_pixel_ownership=True,full_encoder='NOT_READY'))
print(json.dumps(dict(recorded=13,P1=readiness(o,r),repeat=True)))
