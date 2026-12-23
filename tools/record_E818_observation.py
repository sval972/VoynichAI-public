from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E818_io as io
from tools.E818_contract import observation
x=json.load(sys.stdin);assert x.pop('PDF_page')==98;r=io.read(io.BASE+'/observations/98_view_intent.json');assert io.sha(r['path'])==r['sha256']
o=dict(**{k:r[k] for k in ['PDF_page','path','sha256','pixels']},**x,utc=io.now(),known_development_repeat=True,single_view_attested=True,tool='view_image original',single_semantic_observer=True)
gate=observation(o,{k:r[k] for k in ['PDF_page','path','sha256','pixels']});io.write(io.BASE+'/observations/98_observation.json',o)
if o['view_status']!='COMPLETE':io.write(io.BASE+'/observations/stop.json',dict(utc=io.now(),last_PDF_page=98,reason='INCOMPLETE_NO_RETRY'))
io.write(io.BASE+'/observations/table_decision.json',dict(utc=io.now(),**gate,P2='ONE_KNOWN_DEVELOPMENT_REPEAT' if o['view_status']=='COMPLETE' else 'PARTIAL',P3='FULL_ENCODER_NOT_READY',no_independent_historical_review=True))
print(json.dumps(gate))
