from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read
from tools.lookup_source_history import drive
reg=read('data/metadata/E885_preregistration.json');e=read('data/metadata/E885_exposure_log.json');rows=[]
for label,path in [('headers','data/raw/local_models/E885/00_headers.json'),('refusal','data/raw/local_models/E885/00_outer_error.json')]:
 digest=e['raw_paths_SHA256'][path];v=drive('data/metadata/OP006_source_history_index.json',dict(url=reg['URL'],sha256=digest,PDF_pages=None),'data/metadata/E886_'+label+'_history.json');rows.append(dict(label=label,status=v['status'],known_matches=len(v['curated_source_matches'])))
print(json.dumps(rows))
