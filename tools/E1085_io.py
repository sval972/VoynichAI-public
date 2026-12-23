from pathlib import Path
import os,sys,json,hashlib,subprocess
from tools.E896_common import R,local,sha,now,write
from tools.E844_io import read
BASE='results/E1085/v1';SPEC='data/metadata/E1085_input_spec.json';REG='data/metadata/E1085_preregistration.json';FREEZE='data/metadata/E1085_code_freeze.json'

def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g

def verify():
 for p in [REG,FREEZE]:
  for name,h in read(p)['bindings'].items():assert sha(name)==h,name
 from tools.OP012_io import no_partial_backfill
 assert no_partial_backfill()
 from tools.E1074_partial_preservation import check
 assert check()

def packages():sys.path.insert(0,str(local(read(SPEC)['MuPDF_target'])))

def network_runtime():
 from tools.E1067_io import runtime as network
 return network()

def decoder_runtime():
 from tools.E1073_io import runtime as full
 return full()

def runtime():return decoder_runtime()

def stage_runtime(stage):
 assert stage in ['network','decoder']
 return network_runtime()if stage=='network'else decoder_runtime()

def verify_stage(stage):
 verify();assert stage_runtime(stage)==read(FREEZE)[stage+'_runtime_files']

def env():
 e={k:v for k,v in os.environ.items()if k.upper()not in ['PYTHONPATH','PYTHONHOME']};e.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'),XDG_CACHE_HOME=str(R/'cache'));return e

def public(a):
 return dict(P0=a['P0'],status=a['status'],primary=a['primary'],origin_status=a['origin_status'],origin_verified=a['origin_verified'],derived_URI=read(SPEC)['url']if a['origin_verified']else None,URI_kind='DERIVED_FROM_LITERAL_ROOT_RELATIVE_REFERENCE',network_source_requests=a['network_source_requests'],container_common=a['common'],complete_common_contracts_identical=a['complete_common_contracts_identical'],page_inventory_counts=a['page_inventory_counts'],source_entity=a['source_entity'],document_text_extractions=0,document_image_views=0,document_identity_or_version='UNVERIFIED',encoder_or_native_admission=False)

def render(a):
 payload=json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii');assert len(payload)<=read(SPEC)['summary_payload_cap']
 raw=b'E1085 ORIGIN-GATED PDF / CONTAINER AND PAGE METADATA ONLY.\n'+payload+b'\nNo document text or diagram read; no version, encoder or Voynich meaning established.\n';assert len(raw)<=read(SPEC)['view_cap'];return raw

def exact_return(ret,raw):
 assert type(ret)is dict and type(ret.get('exit_code'))is int and ret['exit_code']==0 and ret.get('session_id')is None and type(ret.get('output'))is str and ret['output'].encode('ascii')==raw;return True

def storage():
 paths=set()
 for folder,pattern in [('tools','*E1085*'),('data/metadata','E1085*'),('experiments','E1085*'),('reports','E1085*'),('results/E1085','*'),('data/raw/external_manuscripts/E1085','*'),('logs/storage_resume_2026_10_03','OP_E1085*')]:
  paths.update(p for p in(R/folder).rglob(pattern)if p.is_file())
 n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
