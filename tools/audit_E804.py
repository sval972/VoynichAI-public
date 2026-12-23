"""Independent raw-entity, scheduling and terminal metadata reconstruction."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E804_reference import expected_url,IDENTIFIERS,plan,entity_ready,analyze
B='results/E804/v1/run';RAW='data/raw/external_methods/E804'
def base(i):return B+f'/slot_{i:02d}'
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
 with (R/p).open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
def frozen():
 out={}
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E804_'+name+'.json')['bindings'].items():assert sha(p)==h,p;out[p]=h
 for x in read('data/metadata/E804_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
 reg=read('data/metadata/E804_preregistration.json')
 assert [r['URL'] for r in reg['plans']]==[expected_url(i) for i in range(2)]
 return out
def process(stem):
 l=read(stem+'_launch.json');s=read(stem+'_supervisor.json');assert l['child_pid']==s['child_pid'] and l['parent_pid']==s['parent_pid'] and l['command']==s['command'] and l['utc']<=s['utc'] and s['child_ended']
 for key in ['stdout','stderr']:
  a=s[key+'_raw'];assert (R/a['path']).resolve().is_relative_to(R) and sha(a['path'])==a['sha256'] and (R/a['path']).stat().st_size==a['bytes']
 return l,s
def reconstruct(i):
 b=base(i);p=read(b+'/plan.json');assert plan(p) and p['index']==i;l,s=process(b+'/network')
 assert s['command'][1:3]==['-X','utf8'] and Path(s['command'][3]).resolve()==R/'tools/run_E804.py' and s['command'][4:]==['--request',str(i)] and l['timeout_seconds']<=120
 r=None;body=b''
 if (R/b/'network_start.json').exists():
  n=read(b+'/network_start.json');assert n['index']==i and n['pid']==s['child_pid'] and n['parent_pid']==s['parent_pid'] and n['url']==expected_url(i) and l['utc']<=n['utc']<=s['utc']
 else:assert s['timeout'] or s['returncode']!=0
 if (R/b/'receipt.json').exists():
  r=read(b+'/receipt.json');assert r['index']==i and r['url']==expected_url(i) and r['method']=='GET' and r['GET_attempts']==1 and r['redirects_followed']==0 and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY' and r['credentials_or_cookies'] is False and r['headers_sent']['Accept-Encoding']=='identity' and l['utc']<=r['utc']<=r['finished_utc']<=s['utc']
  if r['body_path']:
   assert r['body_path']==RAW+f'/{i:02d}_entity.bin';body=(R/r['body_path']).read_bytes();assert len(body)==r['bytes']<=2097152 and sha(r['body_path'])==r['sha256']
  if r.get('stream'):
   st=r['stream'];assert st['retained_bytes']==len(body) and st['sha256']==hashlib.sha256(body).hexdigest() and st['byte_cap']==2097152 and sha(st['error_graph_path'])==st['error_graph_sha256']
   assert st['automatic_retry'] is False and st['unclassified_error_fragments_appended_to_entity'] is False and st['strict_wire_framing_validation_claimed'] is False
   lengths=[v for k,v in r['headers'] if k.lower()=='content-length'];assert st['expected_length']==(int(lengths[0]) if lengths else None)
 else:assert s['timeout'] or s['returncode']!=0
 ready=bool(r and entity_ready(r,body,i) and not s['timeout'] and s['returncode']==0)
 return ready,r,body,l,s
def entity(i):
 bindings=frozen();ready,r,body,l,s=reconstruct(i);b=base(i)
 for folder in [b,RAW]:
  for p in (R/folder).rglob('*'):
   if p.is_file():bindings[p.relative_to(R).as_posix()]=sha(p.relative_to(R).as_posix())
 out=dict(utc=now(),status='PASS_SCOPED_ENTITY_RECORDS',index=i,JSON_ready=ready,source_path=r['body_path'] if ready else None,P1='CHECKSUM_RETAINED_JSON_ENTITY_ONLY' if ready else 'NOT_READY',before_any_JSON_parse=True,bindings=bindings)
 write(b+'/entity_audit.json',out);print(json.dumps(dict(status=out['status'],index=i,JSON_ready=ready)))
def final():
 bindings=frozen();start=read(B+'/start.json');summary=read(B+'/summary.json');ledger=read(B+'/ledger.json');rows=[];requests=[];partial=None;last=start['utc'];stop=None
 assert summary['all_owned_children_ended'] and summary['fixed_metadata_scope_closed'] and summary['followup_file_requests']==0 and summary['original_or_native_or_protected_body'] is False
 if summary['parent_deadline_exceeded'] or summary['stop_reason']=='TOTAL_DEADLINE':partial='PARTIAL_TOTAL_DEADLINE'
 else:assert summary['seconds']<=300
 for i in range(2):
  b=base(i)
  if not (R/b/'plan.json').exists():break
  assert stop is None
  ready,r,body,l,s=reconstruct(i);assert l['parent_pid']==start['parent_pid'] and last<=l['utc']
  actual=None
  if not (R/b/'entity_checker_launch.json').exists():
   assert summary['stop_reason']=='TOTAL_DEADLINE' and not (R/b/'analysis.json').exists();partial='PARTIAL_TOTAL_DEADLINE';stop='TOTAL_DEADLINE'
   requests.append(dict(index=i,HTTP_status=r.get('status') if r else None,entity_bytes=len(body) if r else None,analysis=None,P1='NOT_READY',checker_unrun=True));break
  e0,e1=process(b+'/entity_checker');assert e0['parent_pid']==start['parent_pid'] and s['utc']<=e0['utc'] and e0['timeout_seconds']<=30
  assert e1['command'][1:3]==['-X','utf8'] and Path(e1['command'][3]).resolve()==R/'tools/audit_E804.py' and e1['command'][4:]==['--entity',str(i)]
  if e1['returncode']==0 and not e1['timeout']:
   a=read(b+'/entity_audit.json');assert a['status']=='PASS_SCOPED_ENTITY_RECORDS' and a['index']==i and a['JSON_ready']==ready and a['before_any_JSON_parse'] and e0['utc']<=a['utc']<=e1['utc']
   for p,h in a['bindings'].items():assert sha(p)==h,p;bindings[p]=h
   if ready:
    saved=read(b+'/analysis.json');assert saved['after_entity_checker_terminal'] and e1['utc']<=saved['utc'];actual=analyze(body,i);assert saved['analysis']==actual
   else:assert not (R/b/'analysis.json').exists();stop='TRANSPORT_NOT_READY_NO_PARSE'
  else:
   assert not (R/b/'analysis.json').exists();ready=False;stop='ENTITY_CHECK_FAILED_OR_TIMEOUT';partial='PARTIAL_ENTITY_CHECKER_FAILED_OR_TIMEOUT'
  row=dict(index=i,identifier=IDENTIFIERS[i],transport_ready=ready,analysis=actual);rows.append(row)
  completed=read(b+'/completion.json');assert completed['row']==row and completed['stop']==stop and e1['utc']<=completed['utc'];last=completed['utc']
  requests.append(dict(index=i,HTTP_status=r.get('status') if r else None,entity_bytes=len(body) if r else None,analysis=actual,P1='CHECKSUM_RETAINED_JSON_ENTITY_ONLY' if ready else 'NOT_READY'))
  if stop:break
 if summary['stop_reason']=='TOTAL_DEADLINE':assert stop in (None,'TOTAL_DEADLINE');stop='TOTAL_DEADLINE'
 assert summary['completed_slots']==[r['index'] for r in rows] and summary['stop_reason']==stop and last<=summary['utc']
 assert ledger==dict(slots=rows,source_role='Two distinct primary digitizer item metadata records DEVELOPMENT only',file_or_body_requests=0)
 assert len(list((R/B).glob('slot_*')))==len(requests)<=2
 for tag in ['E804_registration_v1',read('data/metadata/E804_code_freeze.json')['qualification_guard_tag'],'E804_freeze_v1','E804_pipeline_v1']:
  g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
  if tag=='E804_pipeline_v1':assert g['worker_pid']==start['parent_pid'] and summary['utc']<=g['finished_utc']
  for suffix in ['.log','_guard.json']:
   p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
 assert read('data/metadata/E804_network_permission.json')['sandbox_permissions']=='require_escalated'
 for folder in [B,RAW]:
  for p in (R/folder).rglob('*'):
   if p.is_file():bindings[p.relative_to(R).as_posix()]=sha(p.relative_to(R).as_posix())
 out=dict(utc=now(),status='PASS_SCOPED_WILLIS_ITEM_METADATA_RECORDS',P0=partial or 'PASS_SCOPED_PROVENANCE',requests=requests,network_starts=len(list((R/B).glob('slot_*/network_start.json'))),entity_bytes=sum(r['entity_bytes'] or 0 for r in requests),fixed_metadata_scope_closed=True,all_owned_children_ended=True,bindings=bindings,checked_bindings=len(bindings),original_or_file_or_native_or_protected_body_requested=False,external_review=False,strict_wire_validation_claimed=False)
 write('results/E804/v1/independent_audit.json',out);print(json.dumps({k:out[k] for k in ['status','P0','network_starts','entity_bytes','checked_bindings']}))
if __name__=='__main__':entity(int(sys.argv[2])) if len(sys.argv)==3 and sys.argv[1]=='--entity' else final() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
