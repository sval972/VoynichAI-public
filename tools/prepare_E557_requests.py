from pathlib import Path
import sys,unittest
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.public_drive_metadata_rows import parse
p=load('data/metadata/E557_preregistration.json');verify_bindings(p['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_public_drive_metadata_rows.py');result=unittest.TextTestRunner(verbosity=2).run(suite);assert result.wasSuccessful() and result.testsRun==8
out=Path('results/E557');out.mkdir(parents=True,exist_ok=True);q=out/'root_metadata_rows.json';binding=Path('data/metadata/E557_request_binding.json');assert not q.exists() and not binding.exists();rows=parse(Path(p['root_path']).read_text(encoding='utf8'));assert len(rows)==4 and all(r['status']=='SAFE_OBSERVED_DOCUMENT_METADATA' and r['kind']=='FOLDER_LABEL' for r in rows)
expected=['Lab_true_color_TIFF Shared folder','Processed_Images Shared folder','Raw TIFFs (not readable by most image viewers) Shared folder','RGB_true_color_JPEG Shared folder'];assert [r['raw_aria_label'] for r in rows]==expected and len({r['doc_id'] for r in rows})==4
dump(q,dict(status='P1_PASS_FOUR_DISTINCT_ROOT_FOLDER_IDS',rows=rows,fixtures=result.testsRun,preliminary_root_metadata_already_inspected=True));requests=[]
for i,r in enumerate(rows,1):
    base='https://drive.google.com/drive/folders/'+r['doc_id'];mobile='https://drive.google.com/drive/mobile/folders/'+r['doc_id'];requests.append(dict(identity='folder_'+str(i),source_label=r['raw_aria_label'],doc_id=r['doc_id'],URL=base,allowed_redirect_URLs=[base,base+'?usp=sharing',mobile,mobile+'?usp=sharing']))
dump(binding,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_child_metadata_requests=True,bindings={q.as_posix():sha(q)},requests=requests,max_bytes_each=p['max_bytes_each'],max_seconds_each=p['max_seconds_each'],max_logical_requests=4,no_retries=True,no_deeper_traversal=True,no_image_preview_or_payload=True));print(dict(status='P1_PASS_REQUESTS_FROZEN',requests=len(requests),fixtures=result.testsRun))
