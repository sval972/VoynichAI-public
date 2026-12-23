from pathlib import Path
import os,sys,json,hashlib,subprocess
from tools.E896_common import R,local,sha,now,write
from tools.E844_io import read
BASE='results/E1057/v1';SPEC='data/metadata/E1057_input_spec.json';REG='data/metadata/E1057_preregistration.json';FREEZE='data/metadata/E1057_code_freeze_v2.json'

def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g

def verify():
 for p in [REG,FREEZE]:
  for name,h in read(p)['bindings'].items():assert sha(name)==h,name
 from tools.E1053_partial_preservation import check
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
 p=a['projection'];return dict(P0=a['P0'],status=a['status'],primary=a['primary'],entry_count=None if p is None else p['entry_count'],identity=None if p is None else p['identity'],dates=None if p is None else p['dates'],PDF_byte_correspondence='NOT_VERIFIED')

def render(a):
 raw=('E1057 fixed version-record metadata only.\n'+json.dumps(public(a),sort_keys=True,separators=(',',':'))+'\nSame provider lineage; no PDF/body-page, generator or decipherment validation.\n').encode('ascii');assert len(raw)<=2048;return raw

def exact_return(ret,raw):
 assert type(ret)is dict and type(ret.get('exit_code'))is int and ret['exit_code']==0 and ret.get('session_id')is None and type(ret.get('output'))is str and ret['output'].encode('ascii')==raw;return True

def storage():
 paths=set()
 for folder,pattern in [('tools','*E1057*'),('data/metadata','E1057*'),('experiments','E1057*'),('reports','E1057*'),('results/E1057','*'),('data/raw/external_methods/E1057','*'),('logs/storage_resume_2026_10_03','OP_E1057*')]:
  paths.update(p for p in(R/folder).rglob(pattern)if p.is_file())
 n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
