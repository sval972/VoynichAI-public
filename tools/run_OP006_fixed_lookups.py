from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import OP006_io as io
from tools.lookup_source_history import drive
io.verify();g=io.read('logs/storage_resume_2026_10_03/OP006_index_build_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'];r=io.read('data/metadata/OP006_preregistration.json')
for name,key in [('known','fixed_positive_lookup'),('unmatched','fixed_unmatched_lookup')]:
    query=r[key];out=drive(io.INDEX,query,io.B+'/'+name+'_lookup.json');io.write(io.B+'/'+name+'_lookup_receipt.json',dict(utc=io.now(),query=query,output=io.B+'/'+name+'_lookup.json',output_sha256=io.sha(io.B+'/'+name+'_lookup.json')));print(json.dumps(dict(case=name,status=out['status'],known_matches=len(out['curated_source_matches']),document_candidates=len(out['document_hits']))))
