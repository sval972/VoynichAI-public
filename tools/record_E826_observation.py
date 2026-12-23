from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E826_io as io
from tools.E826_contract import annotation
x=json.load(sys.stdin);i=x.pop('PDF_page');stem=io.BASE+'/observations/%02d'%i;r=io.read(stem+'_view_intent.json');assert io.sha(r['path'])==r['sha256']
o=dict(**{k:r[k] for k in ['PDF_page','path','sha256','pixels']},**x,utc=io.now(),repeated_known_development=True,tool='view_image original',single_view_attested=True,single_semantic_observer=True)
assert annotation(o,r);io.write(stem+'_observation.json',o)
if o['view_status']!='COMPLETE':io.write(io.BASE+'/observations/stop.json',dict(utc=io.now(),last_PDF_page=i,reason='INCOMPLETE_NO_RETRY'))
print(json.dumps(dict(recorded=i,status=o['view_status'],repeat=True)))
