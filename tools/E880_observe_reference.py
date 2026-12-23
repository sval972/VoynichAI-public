"""Independent validation of retained representations, not repeated imports."""
import re
from datetime import datetime
PROCESS={'subprocess.Popen','os.system','os.posix_spawn','os.spawn','os.exec'}
def valid_text(s,limit):return type(s)is str and len(s)<=limit and all(ord(c)<55296 or ord(c)>57343 for c in s)
def verify_request(value,limits):
 if type(value)is not dict or value.get('environment_values_omitted')is not True:return False,False
 status=value.get('status')
 if status!='COMPLETE':return set(value)=={'status','environment_values_omitted'} and status in ['UNKNOWN_UNSUPPORTED_EVENT_LAYOUT','UNKNOWN_OVERSIZE_OR_NONSCALAR_STRING','UNKNOWN_OVERSIZE_BYTES','UNKNOWN_ARGV_ITEM_CAP','UNKNOWN_UNSUPPORTED_VALUE_TYPE','UNKNOWN_TOTAL_COMMAND_CAP','REDACTED_SENSITIVE_PATTERN'],False
 if set(value)!={'status','executable','argv','cwd','content_units','environment_values_omitted'}:return False,False
 total=0;strings=[]
 def inspect(node,allow_sequence=False):
  nonlocal total
  if type(node)is not dict:return False
  kind=node.get('kind')
  if kind=='None':return set(node)=={'kind'}
  if kind=='str':
   s=node.get('value')
   if set(node)!={'kind','value'} or not valid_text(s,limits['field_scalar_cap']):return False
   total+=len(s);strings.append(s);return True
  if kind=='bytes':
   h=node.get('hex')
   if set(node)!={'kind','hex'} or type(h)is not str or len(h)%2 or len(h)>2*limits['field_scalar_cap'] or any(c not in '0123456789abcdef' for c in h):return False
   raw=bytes.fromhex(h);total+=len(raw)
   strings.append(''.join(chr(b) for b in raw if b<128))
   return True
  if allow_sequence and kind in ['list','tuple']:
   entries=node.get('items');return set(node)=={'kind','items'} and type(entries)is list and len(entries)<=limits['argv_item_cap'] and all(inspect(x) for x in entries)
  return False
 if not inspect(value['executable']) or not inspect(value['argv'],True) or not inspect(value['cwd']) or type(value['content_units'])is not int or total!=value['content_units'] or total>limits['command_scalar_cap']:return False,False
 for s in strings:
  low=s.lower();words=['password','passwd','secret','token','authorization','credential','auth','api_key','api-key','apikey']
  if any(re.search(re.escape(w)+r'\s*[=:]',low) for w in words) or any(low in ['--'+w,'-'+w] for w in words):return False,False
  marker=low.find('://')
  if marker>=0:
   authority=low[marker+3:].split('/',1)[0];parts=authority.split(None,1)
   if parts and '@'in parts[0]:return False,False
 return True,True

def verify_observations(p,reg,worker_pid,worker_end):
 records=p.get('process_observations',[]);denied=p['denied_audit_attempts'];issues=[];safe=0;previous='';stages={'INITIAL','METADATA','TOKENIZER','SERIALIZATION','LOADED_MODULE_ENUMERATION'}|{'IMPORT:'+r['module'] for r in reg['primary_imports']};process_indices=[i for i,r in enumerate(denied) if r['event']in PROCESS]
 if type(records)is not list or len(records)>reg['process_event_cap']:return dict(valid=False,complete_safe_requests=0,issues=['EVENT_COUNT_OR_TYPE'],process_denial_count=len(process_indices),all_process_events_remain_denied=True)
 if [r.get('denial_index') for r in records]!=process_indices:issues.append('DENIAL_LINK_COUNT_OR_ORDER')
 for i,r in enumerate(records):
  try:
   assert set(r)=={'index','denial_index','event','utc','pid','declared_stage','command','callframes','observed_before_policy_denial','executed_child_authorized'} and type(r['index'])is int and r['index']==i and type(r['denial_index'])is int and 0<=r['denial_index']<len(denied)
   d=denied[r['denial_index']];assert r['event']==d['event'] and r['event']in PROCESS and d['kind']=='UNOWNED_PROCESS' and type(r['pid'])is int and r['pid']==worker_pid and r['observed_before_policy_denial']is True and r['executed_child_authorized']is False and r['declared_stage']in stages
   stamp=datetime.fromisoformat(r['utc']);assert stamp.tzinfo is not None and previous<=r['utc'] and p['execution_start_utc']<=r['utc']<=worker_end;previous=r['utc']
   active='INITIAL'
   for stage in p['stage_ledger']:
    if stage['utc']>r['utc']:continue
    if stage['stage']in ['IMPORT_STARTED','IMPORT_COMPLETED']:active='IMPORT:'+stage['module']
    elif stage['stage']in ['METADATA','TOKENIZER','SERIALIZATION','LOADED_MODULE_ENUMERATION']:active=stage['stage']
   assert active==r['declared_stage']
   valid,complete=verify_request(r['command'],reg);assert valid
   f=r['callframes'];assert set(f)=={'status','frames','prefix_truncated','source_lines_locals_environment_read'} and f['source_lines_locals_environment_read']is False and type(f['prefix_truncated'])is bool and type(f['frames'])is list and len(f['frames'])<=reg['frame_prefix_cap'] and f['status']in ['COMPLETE_BOUNDED_PREFIX','UNKNOWN_UNSUPPORTED_FRAME_FIELD']
   for frame in f['frames']:assert set(frame)=={'module','function','filename','line'} and all(valid_text(frame[k],reg['frame_field_scalar_cap']) for k in ['module','function','filename']) and type(frame['line'])is int and frame['line']>=0
   if complete and f['status']=='COMPLETE_BOUNDED_PREFIX' and f['frames']:safe+=1
  except (KeyError,TypeError,ValueError,AssertionError):issues.append('INVALID_OBSERVATION_'+str(i))
 if p.get('process_observation_overflow_count')!=0:issues.append('EVENT_CAP_OVERFLOW')
 return dict(valid=not issues,complete_safe_requests=safe,issues=issues,process_denial_count=len(process_indices),all_process_events_remain_denied=True,not_independent_child_kernel_or_historical_E877_attribution=True)
