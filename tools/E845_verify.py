from tools import E845_io as io
from tools.E845_contract import display
def check_run(rp,out):
 reg=io.parameters(rp);start=io.read(out+'/start.json');end=io.read(out+'/summary.json');last=start['utc'];seen=0;rows=[]
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():break
  l=io.read(stem+'_launch.json');s=io.read(stem+'_supervisor.json');seen+=1
  assert l['command']==s['command']==[io.WORKER,'-X','utf8','tools/E845_worker.py',mode,rp,stem] and l['child_pid']==s['child_pid'] and l['parent_pid']==s['parent_pid']==start['parent_pid'] and 0<l['timeout_seconds']<=60 and s['child_ended'] and last<=l['utc']<=s['utc']<=end['utc'];last=s['utc']
  for k in ['stdout','stderr']:assert io.sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'/complete.json').exists():break
  a=io.read(stem+'/start.json');b=io.read(stem+'/complete.json');assert a['pid']==s['child_pid'] and a['parent_pid']==start['parent_pid'] and a['mode']==b['mode']==mode and a['registration_sha256']==b['registration_sha256']==io.sha(rp) and l['utc']<=a['utc']<=b['utc']<=s['utc'] and b['all_contexts_complete'];rows.append(b['rows'])
 assert seen==end['owned_children_started'] and end['all_owned_children_ended'] and end['parent_pid']==start['parent_pid'] and start['registration_sha256']==io.sha(rp)
 ready=len(rows)==2 and not end['deadline_exceeded'] and end['seconds']<=180
 if ready:
  c=io.read(out+'/comparison.json');assert end['comparison_present'] and last<=c['utc']<=end['utc'] and c['equal']==(rows[0]==rows[1]) and c['producer_sha256']==io.sha(out+'/producer/complete.json') and c['reference_sha256']==io.sha(out+'/reference/complete.json')
  assert end['stop_reason']==('CONTEXTS_AGREE' if c['equal'] else 'CONTEXTS_DISAGREE')
  if c['equal']:assert io.local(out+'/display.txt').read_bytes()==display(rows[0],reg['max_display_scalars']).encode('utf8')
  return dict(P0='PASS_SCOPED_PROVENANCE',P1='SOURCE_BOUND_CONTEXTS_ONLY' if c['equal'] else 'NOT_QUALIFIED',rows=rows)
 assert not end['comparison_present'] and end['stop_reason'] in ['TOTAL_DEADLINE','PRODUCER_FAILED_OR_TIMEOUT','REFERENCE_FAILED_OR_TIMEOUT','MISSING_COMPLETE']
 return dict(P0='PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='NOT_READY',rows=rows)
