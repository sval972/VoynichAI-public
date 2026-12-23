"""Independent byte spans/HTTP receipts; no block parser import or YAML loader."""
from pathlib import Path
import sys,hashlib,re,html
from urllib.parse import urljoin
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','version_page_request_freeze','parent_environment_repair','raw_metadata_request_freeze','method_v2_freeze','output_v2_freeze']:verify_bindings(load('data/metadata/LR078_'+n+'.json')['bindings'])
for tag in ['LR078_EXACT_VERSION_METADATA_PAGE_V2','LR078_EXACT_RAW_VERSION_METADATA','LR078_LITERAL_METADATA_REVIEW_V2']:check_guard(tag)
r=load('results/LR078_raw_metadata_fetch.json');assert r['status']=='COMPLETE_METADATA_BODY' and r['HTTP_GET_hops']==len(r['hops'])<=2
for h in r['hops']:
    b=Path(h['body']).read_bytes();assert len(b)==h['bytes'] and hashlib.sha256(b).hexdigest()==h['sha256'] and not h['capped']
assert r['hops'][-1]['status']==200 and r['bytes']==sum(h['bytes'] for h in r['hops'])
b=Path(r['hops'][-1]['body']).read_bytes();d=load('results/LR078/v2/literal_metadata_blocks.json');assert d['bytes']==len(b) and d['source_sha256']==hashlib.sha256(b).hexdigest()
starts=[m.start() for m in re.finditer(rb'(?m)^\d{2}#VERS#[A-Z]+#*:',b)];assert starts and starts[0]==0 and len(starts)==len(d['records']);bounds=starts+[len(b)];positions={}
for i,record in enumerate(d['records']):
    a,z=bounds[i:i+2];raw=b[a:z].decode('utf8');key=raw.split(':',1)[0];assert record==dict(key_literal=key,start_byte=a,end_byte=z,raw_text=raw);positions.setdefault(key,[]).append(i)
q=load('results/LR078/v2/quality_readiness.json');assert q['field_record_positions']==positions and not q['corpus_admission'] and q['measured_accuracy']==q['item_level_rights']=='UNKNOWN'
version=load('data/metadata/LR077_external_medical_candidate.json')['version_uri'];uri=[d['records'][i]['raw_text'].split(':',1)[1].strip() for i in positions['00#VERS#URI######']];assert uri==[version]
page=load('results/LR078_version_page_fetch.json');rawhtml=Path(page['body']).read_text(encoding='utf8');hrefs=[html.unescape(m.group(1)) for m in re.finditer(r'href="([^"]*)"',rawhtml)];advertised=load('data/metadata/LR078_raw_metadata_request_freeze.json')['advertised_url'];assert any(urljoin(page['url'],h)==advertised for h in hrefs)
dump(Path('results/LR078/v2/independent_metadata_audit.json'),dict(status='pass_literal_fields_byte_spans_and_advertised_source_receipts',all_complete=True,fixtures=9,records=len(d['records']),bytes=len(b),source_sha256=d['source_sha256'],no_block_parser_or_yaml_loader_import=True,corpus_admission=False));print(dict(status='AUDITED_METADATA',records=len(d['records'])))
