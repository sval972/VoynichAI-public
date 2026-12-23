"""Separate raw-entity and terminal-record checker. No E803 producer imports."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E803_reference import expected_url,plan,entity_ready,analyze
B='results/E803/v1/run';RAW='data/raw/external_methods/E803'
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
 with (R/p).open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
def frozen():
 out={}
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E803_'+name+'.json')['bindings'].items():assert sha(p)==h,p;out[p]=h
 for x in read('data/metadata/E803_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
 return out
def process(stem):
 l=read(stem+'_launch.json');s=read(stem+'_supervisor.json')
 assert l['child_pid']==s['child_pid'] and l['parent_pid']==s['parent_pid'] and l['command']==s['command'] and l['utc']<=s['utc'] and s['child_ended']
 for k in ['stdout','stderr']:
  row=s[k+'_raw'];assert (R/row['path']).resolve().is_relative_to(R) and sha(row['path'])==row['sha256'] and (R/row['path']).stat().st_size==row['bytes']
 return l,s
def reconstruct():
 assert plan(read(B+'/plan.json'));l,s=process(B+'/network');r=None;b=b''
 assert s['command'][1:3]==['-X','utf8'] and Path(s['command'][3]).resolve()==R/'tools/run_E803.py' and s['command'][4:]==['--request'] and l['timeout_seconds']<=120
 if (R/B/'network_start.json').exists():
  n=read(B+'/network_start.json');assert n['pid']==s['child_pid'] and n['parent_pid']==s['parent_pid'] and n['url']==expected_url() and l['utc']<=n['utc']<=s['utc']
 else:assert s['timeout'] or s['returncode']!=0
 if (R/B/'receipt.json').exists():
  r=read(B+'/receipt.json');assert r['url']==expected_url() and r['method']=='GET' and r['GET_attempts']==1 and r['redirects_followed']==0 and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY' and r['credentials_or_cookies'] is False and r['headers_sent']['Accept-Encoding']=='identity'
  assert l['utc']<=r['utc']<=r['finished_utc']<=s['utc']
  if r['body_path']:
   assert r['body_path']==RAW+'/00_entity.bin';b=(R/r['body_path']).read_bytes();assert len(b)==r['bytes']<=2097152 and sha(r['body_path'])==r['sha256']
  if r.get('stream'):
   st=r['stream'];assert st['retained_bytes']==len(b) and st['sha256']==hashlib.sha256(b).hexdigest() and st['byte_cap']==2097152 and sha(st['error_graph_path'])==st['error_graph_sha256']
   assert st['automatic_retry'] is False and st['unclassified_error_fragments_appended_to_entity'] is False and st['strict_wire_framing_validation_claimed'] is False
   lengths=[v for k,v in r['headers'] if k.casefold()=='content-length']
   assert st['expected_length']==(int(lengths[0]) if lengths else None)
 else:assert s['timeout'] or s['returncode']!=0
 ready=bool(r and entity_ready(r,b) and not s['timeout'] and s['returncode']==0)
 return ready,r,b,l,s
def entity():
 bindings=frozen();ready,r,b,l,s=reconstruct()
 for folder in [B,RAW]:
  for p in (R/folder).rglob('*'):
   if p.is_file():bindings[p.relative_to(R).as_posix()]=sha(p.relative_to(R).as_posix())
 out=dict(utc=now(),status='PASS_SCOPED_ENTITY_RECORDS',JSON_ready=ready,source_path=r['body_path'] if ready else None,P1='CHECKSUM_RETAINED_JSON_ENTITY_ONLY' if ready else 'NOT_READY',before_any_JSON_parse=True,bindings=bindings)
 write(B+'/entity_audit.json',out);print(json.dumps(dict(status=out['status'],JSON_ready=ready)))
def final():
 bindings=frozen();ready,r,b,l,s=reconstruct();e0,e1=process(B+'/entity_checker');summary=read(B+'/summary.json');ledger=read(B+'/ledger.json');start=read(B+'/start.json')
 assert l['parent_pid']==e0['parent_pid']==start['parent_pid'] and start['utc']<=l['utc'] and s['utc']<=e0['utc'] and e0['timeout_seconds']<=30
 assert e1['command'][1:3]==['-X','utf8'] and Path(e1['command'][3]).resolve()==R/'tools/audit_E803.py' and e1['command'][4:]==['--entity']
 assert summary['all_owned_children_ended'] and not summary['parent_deadline_exceeded'] and summary['seconds']<=180 and summary['fixed_query_closed'] and summary['followup_requests']==0 and summary['original_or_native_or_protected_body'] is False
 checker_ok=e1['returncode']==0 and not e1['timeout'];actual=None
 if checker_ok:
  a=read(B+'/entity_audit.json');assert a['status']=='PASS_SCOPED_ENTITY_RECORDS' and a['JSON_ready']==ready and a['before_any_JSON_parse'] and e0['utc']<=a['utc']<=e1['utc']
  for p,h in a['bindings'].items():assert sha(p)==h,p;bindings[p]=h
  if ready:
   saved=read(B+'/analysis.json');assert e1['utc']<=saved['utc'] and saved['after_entity_checker_terminal'];actual=analyze(b);assert saved['analysis']==actual and summary['stop_reason']=='ONE_QUERY_COMPLETED_NO_FOLLOWUP'
  else:assert not (R/B/'analysis.json').exists() and summary['stop_reason']=='TRANSPORT_NOT_READY_NO_PARSE'
 else:
  assert not (R/B/'analysis.json').exists() and summary['stop_reason']=='ENTITY_CHECK_FAILED_OR_TIMEOUT'
  ready=False
 assert summary['JSON_ready']==ready and summary['parser_executed']==(actual is not None) and e1['utc']<=summary['utc']
 assert ledger==dict(transport_ready=ready,analysis=actual,source_role='Primary digitizer catalogue metadata DEVELOPMENT only',file_or_item_requests=0)
 qualification_tag=read('data/metadata/E803_code_freeze.json')['qualification_guard_tag']
 assert qualification_tag=='E803_qualification_v2'
 for tag in ['E803_registration_v1',qualification_tag,'E803_freeze_v1','E803_pipeline_v1']:
  g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
  if tag=='E803_pipeline_v1':assert g['worker_pid']==start['parent_pid'] and summary['utc']<=g['finished_utc']
  for suffix in ['.log','_guard.json']:
   p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
 assert read('data/metadata/E803_network_permission.json')['sandbox_permissions']=='require_escalated'
 for folder in [B,RAW]:
  for p in (R/folder).rglob('*'):
   if p.is_file():bindings[p.relative_to(R).as_posix()]=sha(p.relative_to(R).as_posix())
 starts=len(list((R/B).glob('network_start.json')));assert starts<=1
 out=dict(utc=now(),status='PASS_SCOPED_WILLIS_PRIMARY_CATALOGUE_RECORDS',P0='PASS_SCOPED_PROVENANCE' if checker_ok else 'PARTIAL_ENTITY_CHECKER_FAILED_OR_TIMEOUT',P1='CHECKSUM_RETAINED_JSON_ENTITY_ONLY' if ready else 'NOT_READY',analysis=actual,planned_GETs=1,network_starts=starts,HTTP_status=r.get('status') if r else None,entity_bytes=len(b) if r else None,fixed_query_closed=True,all_owned_children_ended=True,bindings=bindings,checked_bindings=len(bindings),source_role='Primary catalogue metadata DEVELOPMENT only',source_or_rule_or_native_or_protected_admission=False,external_review=False,strict_wire_validation_claimed=False)
 write('results/E803/v1/independent_audit.json',out);print(json.dumps({k:out[k] for k in ['status','P0','P1','network_starts','entity_bytes','checked_bindings']}))
if __name__=='__main__':entity() if sys.argv[1:]==['--entity'] else final() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
