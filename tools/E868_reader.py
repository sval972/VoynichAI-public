import json
from tools.E865_reader import record

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','producer_reference_agree','prediction_complete_declared_closure']};p=a['projection']
 if p is None:v['closure']=None
 else:
  v['closure']=dict(target_environment=p['target_environment'],reachable_name_count=len(p['reachable_names']),chosen_node_count=len(p['nodes']),requirement_rows=p['requirement_rows'],active_requirement_rows=sum(n['active_requirements'] for n in p['nodes']),inactive_requirement_rows=sum(n['inactive_requirements'] for n in p['nodes']),closure_complete=p['closure_complete'],chosen_nodes=[{k:n[k] for k in ['name','version','tier','kind','requires_python_status','requirement_rows','active_requirements','inactive_requirements','node_issues']} for n in p['nodes']],issues=p['issues'])
 v['limits']='Derived applicability/closure verdict only, no replacement E867raw-header/optional-requirement/license/tag dump; original E867capstop and absent reading artifacts unchanged. Two parser versions share upstream lineage/possible bugs; independent graph walks/manual expected fixtures do not prove full grammar/security. Fixed first-tier selection/no later-version rescue. Planned archives not installed; existing metadata not payload/import/ABI/model proof. E861current-byte/repeat limits/E856design/E855absences/E847flags retained. No request/install/target imports/weights/model/native/language/key/translation.';s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>20000:raise ValueError('derived dependency closure summary cap')
 return s
