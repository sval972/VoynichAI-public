from pathlib import Path
import os,sys,json,hashlib,subprocess
from tools.E896_common import R,local,sha,now,write
from tools.E844_io import read
BASE='results/E1080/v1';SPEC='data/metadata/E1080_input_spec.json';REG='data/metadata/E1080_preregistration.json';FREEZE='data/metadata/E1080_code_freeze.json'

def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g

def verify():
 for p in [REG,FREEZE]:
  for name,h in read(p)['bindings'].items():assert sha(name)==h,name
 from tools.OP012_io import no_partial_backfill
 assert no_partial_backfill()
 from tools.E1074_partial_preservation import check
 assert check()

def runtime():
 import urllib.request,ssl,http.client,email.message,xml.etree.ElementTree,xml.parsers.expat,pyexpat,_elementtree,_ssl,socket
 from tools.E1047_lifecycle import runtime as base
 mods=[urllib.request,urllib.error,ssl,http.client,email.message,xml.etree.ElementTree,xml.parsers.expat,pyexpat,_elementtree,_ssl,socket]
 paths={v['path']for v in base()}|{m.__file__.replace('\\','/')for m in mods if getattr(m,'__file__',None)}
 return[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(paths)]

def env():
 e=dict(os.environ);e.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'),XDG_CACHE_HOME=str(R/'cache'));return e

def public(a):
 p=a['projection']
 return dict(P0=a['P0'],status=a['status'],primary=a['primary'],complete_ledgers_identical=a['complete_ledgers_identical'],metadata=None if p is None else p['summary'],image_pixels_and_services_unopened=True)
def render(a):
 payload=json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii');assert len(payload)<=read(SPEC)['summary_payload_cap']
 raw=b'E1080 EXACT RESOURCE / COMPLETE MANIFEST METADATA ONLY.\n'+payload+b'\nNo image, physical reading, historical truth or Voynich meaning established.\n';assert len(raw)<=read(SPEC)['view_cap'];return raw

def exact_return(ret,raw):
 assert type(ret)is dict and type(ret.get('exit_code'))is int and ret['exit_code']==0 and ret.get('session_id')is None and type(ret.get('output'))is str and ret['output'].encode('ascii')==raw;return True

def storage():
 paths=set()
 for folder,pattern in [('tools','*E1080*'),('data/metadata','E1080*'),('experiments','E1080*'),('reports','E1080*'),('results/E1080','*'),('data/raw/external_manuscripts/E1080','*'),('logs/storage_resume_2026_10_03','OP_E1080*')]:
  paths.update(p for p in(R/folder).rglob(pattern)if p.is_file())
 n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
