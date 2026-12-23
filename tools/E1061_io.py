from tools.E896_common import R,local,sha,now,write
from tools.E844_io import read
from tools.E991_ledger_io import canonical
from tools.OP012_io import no_partial_backfill
from tools.E1054_io import runtime
BASE='results/E1061/v1';SPEC='data/metadata/E1061_input_spec.json';REG='data/metadata/E1061_preregistration.json';FREEZE='data/metadata/E1061_code_freeze.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g
def verify():
 for name in [REG,FREEZE]:
  for p,h in read(name)['bindings'].items():assert sha(p)==h,p
 assert no_partial_backfill()
def storage():
 n=sum(p.stat().st_size for p in(R/'results/E1061').rglob('*')if p.is_file());s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
def config(path,owned):
 c=read(path);assert type(c)is dict and c['problem']==read(SPEC)
 if owned:
  assert local(path).is_relative_to(local(BASE+'/qualification'));assert type(c['grid'])is dict and set(c['grid'])=={'i','j'}
  assert all(type(v)is list and 0<len(v)<=8 and all(type(k)is int for k in v)for v in c['grid'].values());assert all(1<=i<=99 for i in c['grid']['i'])and all(1<=j<=200 for j in c['grid']['j'])
 else:verify();assert path==BASE+'/actual_config.json'and c==dict(problem=read(SPEC))
 return c
