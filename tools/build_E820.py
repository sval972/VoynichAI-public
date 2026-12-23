"""Fresh twelve-page pipeline with exact schedule/token-bounded count changes."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[1]
old='[89,90,91,92,93,94,95,96,97]';new='[9,10,11,12,13,14,15,16,17,18,19,20]'
names=['E817_io.py','E817_contract.py','E817_reference.py','E817_geometry.py','E817_render_process.py','audit_E817.py','run_E817_geometry.py','run_E817_geometry_audit.py','run_E817_pre_view.py','run_E817_final.py','prepare_E817_next_view.py','render_E817.py','record_E817_observation.py']
for name in names:
    t=(R/'tools'/name).read_text(encoding='utf8').replace('E817','E820').replace(old,new).replace('[88,89,90,91,92,93,94,95,96]','[8,9,10,11,12,13,14,15,16,17,18,19]').replace('[[89,92],[93,97]]','[[9,14],[15,20]]')
    t=t.replace('nine fixed pages','twelve fixed pages').replace('ALL_NINE','ALL_TWELVE').replace('E820_qualification_v4','E820_qualification_v1')
    if name in ['audit_E817.py','render_E817.py']:t=re.sub(r'(!=|==|<)9(?!\d)',lambda m:m[1]+'12',t)
    if name=='audit_E817.py':t=t.replace("'PRECEDING_RULES_PARTIAL_OR_UNKNOWN'","'PLACES_PARTIAL_OR_UNKNOWN'").replace('rule_anchors=anchors','position_anchors=anchors').replace('rule_decision.json','position_decision.json')
    if name in ['audit_E817.py','render_E817.py']:
        assert '167772160' in t and '97772160' not in t
    with (R/'tools'/name.replace('E817','E820')).open('x',encoding='utf8') as f:f.write(t)
t=(R/'tools/qualify_E817_driver_v4.py').read_text(encoding='utf8').replace('E817','E820').replace('/qualification_v4','/qualification').replace('E820_qualification_v4','E820_qualification_v1').replace(old,new).replace('[1620,1740]','[420,540]').replace('[1740,1860]','[705,585]').replace('fresh105page9schedule','fresh105page12schedule')
a=t.index('# Numbered rule-literal inventory controls');b=t.index('saved=(io.R',a)
t=t[:a]+'''# Five documentary place-definition records, synthetic descriptions only.
keys=['A','E','I','O','u']
literals=[dict(text='Fixture Place'+k,role='PLACE_'+k,confidence='HIGH') for k in keys]
fields={k:dict(PDF_page=9,literal_index=j,value='Fixture Place'+k,position_description='fixture position '+k,relation_confidence='HIGH',basis='DIRECT_PROSE') for j,k in enumerate(keys)}
obs=[dict(PDF_page=i,view_status='COMPLETE',visible_literals=copy.deepcopy(literals)) for i in [9,10,21]]
for mode in ['valid','missing','medium','medium_relation','empty_position','wrong_basis','cross_leaf','outside_window','wrong_value','wrong_role','bool_index','wrong_page','missing_page','incomplete_page']:
 oo=copy.deepcopy(obs);dd=dict(position_fields=copy.deepcopy(fields))
 if mode=='missing':dd['position_fields']['u']=None
 elif mode=='medium':oo[0]['visible_literals'][4]['confidence']='MEDIUM'
 elif mode=='medium_relation':dd['position_fields']['u']['relation_confidence']='MEDIUM'
 elif mode=='empty_position':dd['position_fields']['u']['position_description']=''
 elif mode=='wrong_basis':dd['position_fields']['u']['basis']='BORROWED_LATER_EDITION'
 elif mode=='cross_leaf':dd['position_fields']['u']['PDF_page']=10
 elif mode=='outside_window':
  for f in dd['position_fields'].values():f['PDF_page']=21
 elif mode=='wrong_value':dd['position_fields']['u']['value']='other'
 elif mode=='wrong_role':oo[0]['visible_literals'][1]['role']='OTHER'
 elif mode=='bool_index':dd['position_fields']['A']['literal_index']=True
 elif mode=='wrong_page':dd['position_fields']['A']['PDF_page']=True
 elif mode=='missing_page':dd['position_fields']['u']['PDF_page']=99
 elif mode=='incomplete_page':oo[0]['view_status']='TRUNCATED'
 values=[]
 for module in [p,q]:
  try:values.append(module.identity(oo,dd))
  except (AssertionError,ValueError,KeyError):values.append('REJECT')
 assert values[0]==values[1],(mode,values)
 if mode in ['valid','cross_leaf']:assert values[0][0]=='FIVE_PLACE_RECORDS_LOCATED'
 elif mode in ['missing','medium','medium_relation','empty_position','outside_window','incomplete_page']:assert values[0][0]=='PLACES_PARTIAL_OR_UNKNOWN'
 else:assert values[0]=='REJECT'
 cases.append('five-place-record-'+mode)

'''+t[b:]
t=t.replace("'complete_identity'","'complete_positions'").replace("'partial_identity'","'partial_positions'")
start=t.index("for mode in ['complete_positions'")
prefix=t[:start];stage=t[start:]
stage=stage.replace("literals=[dict(text='Fixture Rule'+str(k),role='RULE_'+str(k),confidence='HIGH') for k in range(1,5)] if i==89 else []", "literals=[dict(text='Fixture Place'+k,role='PLACE_'+k,confidence='HIGH') for k in ['A','E','I','O','u']] if i==9 else []")
stage=re.sub(r'\bi==92(?!\d)','i==14',stage).replace('last_PDF_page=92','last_PDF_page=14')
stage=stage.replace("fields={str(k):dict(PDF_page=89,literal_index=k-1,value='Fixture Rule'+str(k)) for k in range(1,5)}", "fields={k:dict(PDF_page=9,literal_index=j,value='Fixture Place'+k,position_description='fixture position '+k,relation_confidence='HIGH',basis='DIRECT_PROSE') for j,k in enumerate(['A','E','I','O','u'])}")
stage=stage.replace("fields['4']=None","fields['u']=None").replace('rule_fields=fields','position_fields=fields').replace('rule_decision.json','position_decision.json').replace("'PRECEDING_RULES_PARTIAL_OR_UNKNOWN'","'PLACES_PARTIAL_OR_UNKNOWN'").replace("'FOUR_PRECEDING_RULES_LOCATED'","'FIVE_PLACE_RECORDS_LOCATED'")
t=prefix+stage
assert "if i==9 else []" in t and "last_PDF_page=14" in t and "'E820_qualification_v1'" in t and '==97772160' not in t
with (R/'tools/qualify_E820_driver.py').open('x',encoding='utf8') as f:f.write(t)
print('E820 exact-schedule derivative built, cap unchanged; source unaccessed.')
