from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
def create(path,text):
    p=Path(path);assert not p.exists();p.write_text(text,encoding='utf8')
protocol='experiments/E559_OPTICAL_SIZE_AND_PUBLIC_FILE_VIEW_METADATA_PROTOCOL.md';create(protocol,'''# E559 — Literal file-size fields and three public metadata pages

Before observing size fields, qualify eight source-free column-label fixtures and apply the reader only to saved E557 root and E558 f1r HTML. Retain all literal column IDs/labels/raw tags; do not convert rounded UI sizes into exact payload length. P1: each of the 42 f1r candidates has an explicit size label in column1. No bytes or source meaning is inferred from its name.

Freeze three exact public file-view metadata URLs from observed IDs: root READ ME.pdf, the first processed f1r TIFF, and the raw filename ending MB450RB_001_F.tif. Selection uses source order/name only, no outcome or image feature. At most three logical verified-TLS text/html GETs, 4MiB and60seconds each, no retries; exact same-ID canonical URLs only. No rendering, scripts, authentication, image/thumbnail/preview/PDF payload or file download. No other page. Expected under12MiB/seconds-to-minutes, no long run/GPU/Azure.

P2: at least one public metadata page supplies a literal public download URL tied to its exact selected ID. Extract only https public URL strings under drive.google.com or drive.usercontent.google.com, retain literal representations, do not follow yet. Reject login/auth URLs; no credentials or account tokens. JSON quoted-string decoding is a non-executing representation view. Public metadata URLs are leads, not authorization to relax resource/size/frame checks. Record refusals and unknowns.

Freeze output/receipts before independent raw-attribute label and string/ID/request/hash checks. Preserve partial-directory caveat, original parser refusal and all protected corpus boundaries. No optical pixel or source-code instruction execution. Report plain language and local commit before further payload decisions.
''')
source=Path('tools/acquire_E558_metadata.py').read_text(encoding='utf8').replace('E558','E559').replace("len(b['requests'])==b['max_logical_requests']==2","len(b['requests'])==b['max_logical_requests']==3").replace('TWO_LOGICAL_METADATA_ATTEMPTS_COMPLETE','THREE_LOGICAL_METADATA_ATTEMPTS_COMPLETE');create('tools/acquire_E559_metadata.py',source)
paths=[protocol,'tools/prepare_E559_registration.py','tools/acquire_E559_metadata.py','tools/summarize_E559_metadata.py','tools/verify_E559_metadata.py','src/corpus/explicit_listing_columns.py','tests/test_explicit_listing_columns.py','results/E557/root_metadata_rows.json','results/E558/observed_child_metadata.json','results/E558/request_summary.json','results/E558/retention_validation.json'];target=Path('data/metadata/E559_preregistration.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_size_field_or_file_view_application=True,bindings={s:sha(s) for s in paths},max_bytes_each=4194304,max_seconds_each=60))
root=load('results/E557/root_metadata_rows.json')['rows'];readme=[r for r in root if r['raw_aria_label']=='READ ME.pdf PDF Shared'];groups=load('results/E558/observed_child_metadata.json')['groups'];processed=groups[0]['observed_rows'][0];raw=[r for r in groups[1]['observed_rows'] if r['raw_aria_label']=='Voynich_1r+MB450RB_001_F.tif Image Shared'];assert len(readme)==len(raw)==1
requests=[]
for identity,r in [('README',readme[0]),('processed_first_TIFF',processed),('raw_MB450RB_001',raw[0])]:
    url='https://drive.google.com/file/d/'+r['doc_id']+'/view';requests.append(dict(identity=identity,doc_id=r['doc_id'],source_label=r['raw_aria_label'],URL=url,allowed_redirect_URLs=[url,url+'?usp=sharing']))
binding=Path('data/metadata/E559_request_binding.json');assert not binding.exists();dump(binding,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_file_view_requests=True,bindings={target.as_posix():sha(target)},requests=requests,max_bytes_each=4194304,max_seconds_each=60,max_logical_requests=3,no_retries=True,no_payload=True));Path('results/E559').mkdir(parents=True,exist_ok=True);registration_commit('E559',paths+[target.as_posix(),binding.as_posix()],'Freeze literal optical sizes and three public file metadata pages without payloads')
