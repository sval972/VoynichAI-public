from pathlib import Path
import os,sys,json,hashlib
from tools.E896_common import R,local,sha,now,write
from tools.E844_io import read
BASE='results/E1059/v1';REG='data/metadata/E1059_preregistration.json';FREEZE='data/metadata/E1059_code_freeze.json'

def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g

def verify():
 for name in [REG,FREEZE]:
  for p,h in read(name)['bindings'].items():assert sha(p)==h,p
 from tools.OP012_io import no_partial_backfill
 assert no_partial_backfill()
 for p in ['data/metadata/E1046_code_freeze.json','results/E1043/v1/source_reading/whole_source_utf8.txt','results/E1047/v1/source_reading/whole_source_quoted_ascii.txt']:assert not local(p).exists()

def runtime():
 from tools.E1054_io import runtime as base
 return base()

def env():
 e=dict(os.environ);e.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'),XDG_CACHE_HOME=str(R/'cache'));return e

def plan():
 r=read(REG);return dict(prior_claims=r['prior_claims'],old_paper=r['old_paper'],new_paper=r['new_paper'],old_files=r['old_files'],claims=r['claims'],template=r['template'],contexts=read('data/metadata/E1059_context_inputs.json')['inputs'],inherited_claims=r['inherited_claims'],new_claims=r['new_claims'],artifact_root=BASE,input_bindings=r['bindings'],metadata_file_cap=r['metadata_file_cap'],metadata_total_cap=r['metadata_total_cap'],actor_seconds=r['actor_seconds'])

def validate(c,owned):
 assert type(c)is dict and set(c)=={'plan','faults'};p=c['plan']
 if not owned:assert p==plan()and c['faults']=={}
 assert type(p['inherited_claims'])is int and type(p['new_claims'])is int and p['new_claims']==len(p['claims'])and p['inherited_claims']>=0
 paths=set(p['old_files'])|{p['prior_claims'],p['template']}|{x['source']for x in p['claims']}|{x['path']for x in p['contexts']};total=0
 for path in paths:
  f=local(path)
  if owned:assert f.is_relative_to(local(BASE+'/qualification'))
  assert path in p['input_bindings']and f.is_file()and f.stat().st_size<=p['metadata_file_cap']and sha(path)==p['input_bindings'][path];total+=f.stat().st_size
 assert total<=p['metadata_total_cap']and {x.relative_to(R).as_posix()for x in local(p['old_paper']).iterdir()if x.is_file()}==set(p['old_files'])
 for path,h in p['old_files'].items():assert sha(path)==h
 for x in p['contexts']:assert x['SHA256']==p['input_bindings'][x['path']]
 if owned:
  for path in [p['old_paper'],p['new_paper'],p['artifact_root']]:assert local(path).is_relative_to(local(BASE+'/qualification'))
 return True

def context(p):return{x['key']:read(x['path'])for x in p['contexts']}

def public(a):return{k:a[k]for k in ['P0','P1','inherited_claims','new_claims','total_claims','earlier_files_byte_unchanged','old_claim_table_prefix_exact','selected_context_constraints_pass','local_links_checked','no_new_empirical_experiment_or_figure','same_agent_not_external_scholarly_review']}

def render(a):
 raw=('E1059 retrospective internal v0.21 audit only.\n'+json.dumps(public(a),sort_keys=True,separators=(',',':'))+'\nNo new source/native/model admission or empirical experiment; internal/unsubmitted/unpublished.\n').encode('ascii');assert len(raw)<=2048;return raw

def exact_return(ret,raw):
 assert type(ret)is dict and type(ret.get('exit_code'))is int and ret['exit_code']==0 and ret.get('session_id')is None and type(ret.get('output'))is str and ret['output'].encode('ascii')==raw;return True

def storage():
 paths=set()
 for folder,pattern in [('tools','*E1059*'),('data/metadata','E1059*'),('experiments','E1059*'),('reports','E1059*'),('results/E1059','*'),('papers/component_cipher_controls/v0.21','*'),('logs/storage_resume_2026_10_03','OP_E1059*')]:paths.update(p for p in(R/folder).rglob(pattern)if p.is_file())
 n=sum(p.stat().st_size for p in paths);r=read(REG);assert n+r['reserve']<r['artifact_cap'];return n
