from pathlib import Path
import os,sys,json,hashlib
from tools.E896_common import R,local,sha,now,write
from tools.E844_io import read
BASE='results/E1058/v1';SPEC='data/metadata/E1058_input_spec.json';REG='data/metadata/E1058_preregistration.json';FREEZE='data/metadata/E1058_code_freeze.json'

def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g

def verify():
 for path in [REG,FREEZE]:
  for p,h in read(path)['bindings'].items():assert sha(p)==h,p
 from tools.E1053_partial_preservation import check
 assert check()

def runtime():
 from tools.E1054_io import runtime as base
 return base()

def env():
 e=dict(os.environ);e.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'),XDG_CACHE_HOME=str(R/'cache'));return e

def validate(c,owned):
 s=read(SPEC);assert type(c)is dict and set(c)<={'sources','split','faults'}and type(c['sources'])is list and 1<=len(c['sources'])<=6;paths=[];total=0
 for item in c['sources']+[c['split']]:
  assert type(item)is dict and set(item)=={'path','bytes','SHA256'}and type(item['bytes'])is int and 0<=item['bytes']<=s['input_file_cap'];path=local(item['path']);assert path.stat().st_size==item['bytes']and sha(item['path'])==item['SHA256'];total+=item['bytes']
  if owned:assert path.is_relative_to(local(BASE+'/qualification'))
  paths.append(item['path'])
 assert len(set(paths))==len(paths)and total<=s['input_total_cap']
 if not owned:
  reg=read(REG);assert set(c)=={'sources','split'}and paths==s['sources']+[s['split']]
  for item in c['sources']+[c['split']]:assert item['SHA256']==reg['bindings'][item['path']]
 return True

def public(a):
 values=None if a['projection']is None else[dict(view=x['view'],rank=x['design']['rank'],nullity=x['design']['nullity'],additional_aliases=x['design']['additional_aliases'],estimable_contrasts=sum(c['estimable']for c in x['design']['contrasts']),total_contrasts=len(x['design']['contrasts']),minimum_additional_profile_rows=x['design']['minimum_additional_profile_rows'])for x in a['projection']]
 return dict(P0=a['P0'],status=a['status'],primary=a['primary'],views=values,E007_sampling_gate='UNCHANGED_0_OF_480',response_values=0)

def render(a):
 raw=('E1058 saved TRAIN metadata additive design only.\n'+json.dumps(public(a),sort_keys=True,separators=(',',':'))+'\nAlgebraic estimability is conditional; no effect, causal truth, word meaning or decipherment.\n').encode('ascii');assert len(raw)<=2048;return raw

def exact_return(ret,raw):
 assert type(ret)is dict and type(ret.get('exit_code'))is int and ret['exit_code']==0 and ret.get('session_id')is None and type(ret.get('output'))is str and ret['output'].encode('ascii')==raw;return True

def storage():
 paths=set()
 for folder,pattern in [('tools','*E1058*'),('data/metadata','E1058*'),('experiments','E1058*'),('reports','E1058*'),('results/E1058','*'),('logs/storage_resume_2026_10_03','OP_E1058*')]:paths.update(p for p in(R/folder).rglob(pattern)if p.is_file())
 n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
