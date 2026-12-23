from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E890_io as io
from tools.lookup_source_history import drive
sources=[];a=io.read('results/E890/v1/independent_audit.json');assert not a['prediction_fixed_layout_and_synthetic_preprocess_agree']
for mode in ['producer','reference']:
 p='results/E890/v1/run/'+mode+'.json';s=io.identity(io.local(p),2**22);assert s['SHA256']==a['bindings'][p];sources.append(dict(label=mode,path=p,**s));drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=s['SHA256'],PDF_pages=None),'data/metadata/E891_'+mode+'_source_history.json')
io.write('data/metadata/E891_source_identities.json',dict(utc=io.now(),sources=sources,preparation_stat_hash_only_no_new_semantic_field_view=True));print('E891 retained receipt identities/history prepared without selected-field interpretation')
