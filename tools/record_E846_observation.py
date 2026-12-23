from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E846_io as io
from tools.E846_contract import observation
path,*override=sys.argv[1:];base=io.BASE+'/observations';reg=io.read('data/metadata/E846_preregistration.json')
if override:
 assert len(override)==1 and override[0].startswith(io.BASE+'/qualification/record_');base=override[0]
v=io.read(path);page=v.pop('PDF_page');assert type(page)is int and page in [31,32];stem=base+f'/{page:02}';i=io.read(stem+'_view_intent.json')
if override:assert i['SYNTHETIC']
assert io.sha(i['path'])==i['sha256'];out=dict(**{k:i[k] for k in ['PDF_page','path','sha256','pixels']},**v,utc=io.now(),input_path=path,input_sha256=io.sha(path),single_full_page_original_view_attested=True,single_semantic_observer_not_external_review=True)
assert observation(out,i,reg['record_keys']);io.write(stem+'_observation.json',out)
if out['view_status']!='COMPLETE':io.write(base+'/stop.json',dict(utc=io.now(),reason='INCOMPLETE_VIEW_NO_RETRY_OR_NEXT_PAGE',last_PDF_page=page))
print('E846 page observation retained')
