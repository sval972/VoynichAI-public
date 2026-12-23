from tools import E848_io as io
from tools.E848_reference import inspect
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');last=start['utc'];values=[];count=0;required=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():required=False;break
  l=io.read(stem+'_launch.json');s=io.read(stem+'_supervisor.json');count+=1
  assert l['command']==s['command']==[io.WORKER,'-X','utf8','tools/E848_worker.py',mode,source,stem+'.json'] and l['child_pid']==s['child_pid'] and l['parent_pid']==s['parent_pid']==start['parent_pid'] and last<=l['utc']<=s['utc']<=end['utc'] and 0<l['timeout_seconds']<=30 and s['child_ended'];last=s['utc']
  for k in ['stdout','stderr']:assert io.sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').exists():required=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['source_sha256']==io.sha(source);values.append(r['value'])
 assert end['children']==count and end['all_owned_children_ended'] and end['network_requests']==0
 complete=required and len(values)==2 and end['seconds']<=120
 assert complete==end['complete']
 if complete:assert values[0]==values[1]==inspect(io.local(source).read_bytes())
 value=values[0] if complete else None
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='PREDICATE_DIAGNOSIS_ONLY' if complete else 'NOT_READY',P2='EXPLORATORY_METADATA_UNDER_EXPLICIT_CHANGED_RULE' if value and value['projection']is not None else 'NOT_READY',P3='NO_MODEL_OR_NATIVE',value=value,all_owned_children_ended=True)
