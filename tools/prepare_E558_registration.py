from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
def create(path,text):
    p=Path(path);assert not p.exists();p.write_text(text,encoding='utf8')
protocol='experiments/E558_F1R_OPTICAL_FILE_METADATA_PROTOCOL.md';create(protocol,'''# E558 — Two exact f1r folder listings, metadata only

Motivation: E557 observes two folders with full-page f1r metadata identities, under processed images and raw TIFFs. No image has been admitted. Before any deeper request, bind these two observed IDs in their prior source rows and freeze the following scope.

At most two logical ordinary verified-TLS GETs, one per selected public f1r folder, no retries, 4 MiB and 60 seconds each. Exact same-ID desktop/mobile redirects only; no login, scripts, preview, thumbnail, image, PDF, archive, HEAD/range/probe, or traversal below these two listings. Preserve all bodies, headers, refusals and hashes. No request to other pages or the root README in this experiment. Expected seconds to a few minutes, under8MiB, no GPU/Azure/hour run.

Reuse the ten-fixture-qualified E557 v2 row/filename reader unchanged. P1: both chosen public folders yield at least one safe observed file-like row. P2: at least one literal file label explicitly encodes full-page f1r without conflicting folio identities. These are metadata availability predictions, not correctness, format, spectral-band or calibration claims. Names without folio tokens remain unassigned even under an f1r parent. Keep uncertain/partial directory coverage; no absence claim. Full-page identity remains candidate-only pending payload/header/provenance checks.

Freeze all observed rows, source receipts and exact candidate inventory before independent element-tree/ID/filename/folio checks reusing the frozen E557 independent audit definitions. No fitted selection or native pixels. Source-free tests already qualified the unchanged reader. Log documentary names only, preserve TRAIN/VAL/FINAL boundaries. Report plain-language question, approach, findings, limitations and next step; local commit. Any further metadata/schema correction is explicitly versioned before new requests.
''')
source=Path('tools/acquire_E557_metadata_v2.py').read_text(encoding='utf8')
source=source.replace("verify_bindings(load('data/metadata/E557_v2_binding.json')['bindings']);",'').replace('E557','E558').replace("len(b['requests'])==b['max_logical_requests']==4","len(b['requests'])==b['max_logical_requests']==2").replace('FOUR_LOGICAL_METADATA_ATTEMPTS_COMPLETE','TWO_LOGICAL_METADATA_ATTEMPTS_COMPLETE')
create('tools/acquire_E558_metadata.py',source)
freeze=Path('tools/freeze_E557_inventory_v2.py').read_text(encoding='utf8').replace("verify_bindings(load('data/metadata/E557_v2_binding.json')['bindings']);",'').replace('E557','E558').replace('E558_FOUR_METADATA_LISTINGS','E558_TWO_F1R_METADATA_LISTINGS')
freeze=freeze.replace("dump(t,dict(groups=groups,P2=", "dump(t,dict(groups=groups,P1=all(any(r['status']=='SAFE_OBSERVED_DOCUMENT_METADATA' and r['kind']=='NONFOLDER_ROW_FORMAT_UNVERIFIED' for r in g['observed_rows']) for g in groups),P2=")
create('tools/freeze_E558_inventory.py',freeze)
original='tools/verify_E557_inventory_v2.py';tree=ast.parse(Path(original).read_text(encoding='utf8'));names={'Tree','walk','observed','independent_pages','audit'};segments=[ast.get_source_segment(Path(original).read_text(encoding='utf8'),n) for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in names];assert len(segments)==5
audit='''from pathlib import Path
from html.parser import HTMLParser
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
'''+ '\n\n'.join(segments)+'''
p=load('data/metadata/E558_preregistration.json');b=load('data/metadata/E558_request_binding.json');f=load('data/metadata/E558_observation_freeze.json')
for a in [p,b,f]:verify_bindings(a['bindings'])
check_guard('E558_TWO_F1R_METADATA_LISTINGS');summary=load('results/E558/request_summary.json');obs=load('results/E558/observed_child_metadata.json');assert len(b['requests'])==len(summary['requests'])==len(obs['groups'])==2;count=0
for q,r,g in zip(b['requests'],summary['requests'],obs['groups']):
    assert q['identity']==r['identity']==g['identity'] and q['URL']==r['URL'] and r['no_retry'] and r['verified_TLS']
    source=[x for x in load('results/E557/observed_child_metadata.json')['f1r_metadata_candidates'] if x['row']['doc_id']==q['doc_id']];assert len(source)==1 and source[0]['row']['f1r_identity_candidate'] and source[0]['row']['kind']=='FOLDER_LABEL'
    if r['status']=='METADATA_RETAINED_NO_PAYLOAD':
        assert r['HTTP_status']==200 and r['final_URL'] in q['allowed_redirect_URLs'] and r['content_type']=='text/html' and r['bytes']==Path(r['raw_path']).stat().st_size<=4194304 and sha(r['raw_path'])==r['sha256'];count+=audit(r['raw_path'],g['observed_rows'])
matches=[dict(folder=g['identity'],row=r) for g in obs['groups'] for r in g['observed_rows'] if r.get('f1r_identity_candidate')];assert obs['f1r_metadata_candidates']==matches;dump(Path('results/E558/independent_metadata_audit.json'),dict(status='pass_scoped_f1r_metadata_audit',child_rows=count,logical_requests=2,f1r_candidates=len(matches),independent_tree_and_folio_token_checks=True,unchanged_frozen_E557_audit_definitions=True,shared_HTML_tokenization_disclosed=True,no_native_payload=True,no_directory_completeness_claim=True));print(dict(status='pass',child_rows=count,candidates=len(matches)))
'''
create('tools/verify_E558_inventory.py',audit)
paths=[protocol,'tools/prepare_E558_registration.py','tools/acquire_E558_metadata.py','tools/freeze_E558_inventory.py','tools/verify_E558_inventory.py','src/corpus/public_drive_metadata_rows_v2.py','tests/test_public_drive_metadata_rows_v2.py',original,'results/E557/observed_child_metadata.json','results/E557/independent_metadata_audit.json','results/E557/retention_validation.json'];target=Path('data/metadata/E558_preregistration.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_f1r_child_requests=True,bindings={s:sha(s) for s in paths},max_requests=2,max_bytes_each=4194304,max_seconds_each=60,no_native_payload=True));requests=[]
for i,c in enumerate(load('results/E557/observed_child_metadata.json')['f1r_metadata_candidates'],1):
    r=c['row'];assert r['kind']=='FOLDER_LABEL';base='https://drive.google.com/drive/folders/'+r['doc_id'];mobile='https://drive.google.com/drive/mobile/folders/'+r['doc_id'];requests.append(dict(identity='f1r_folder_'+str(i),source_label=r['raw_aria_label'],source_parent=c['folder'],doc_id=r['doc_id'],URL=base,allowed_redirect_URLs=[base,base+'?usp=sharing',mobile,mobile+'?usp=sharing']))
binding=Path('data/metadata/E558_request_binding.json');assert not binding.exists();dump(binding,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_child_metadata_requests=True,bindings={target.as_posix():sha(target)},requests=requests,max_bytes_each=4194304,max_seconds_each=60,max_logical_requests=2,no_retries=True,no_deeper_traversal=True,no_image_preview_or_payload=True));Path('results/E558').mkdir(parents=True,exist_ok=True)
registration_commit('E558',paths+[target.as_posix(),binding.as_posix()],'Freeze two exact TRAIN f1r optical folder metadata requests without pixels')
