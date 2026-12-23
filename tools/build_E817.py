"""Fresh nine-page derivative of E815; no frozen earlier file is changed."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[1]
old='[1,2,3,4,5,6,7,8,98,99,100,101,102,103,104,105]';new='[89,90,91,92,93,94,95,96,97]'
names=['E815_io.py','E815_contract.py','E815_reference.py','E815_geometry.py','E815_render_process.py','audit_E815.py','run_E815_geometry.py','run_E815_geometry_audit.py','run_E815_pre_view.py','run_E815_final.py','prepare_E815_next_view.py','render_E815.py','record_E815_observation.py']
for name in names:
    t=(R/'tools'/name).read_text(encoding='utf8').replace('E815','E817').replace(old,new).replace('[0,1,2,3,4,5,6,7,97,98,99,100,101,102,103,104]','[88,89,90,91,92,93,94,95,96]').replace('[[1,8],[98,105]]','[[89,92],[93,97]]')
    t=t.replace('sixteen fixed pages','nine fixed pages').replace('ALL_SIXTEEN','ALL_NINE')
    if name in ['audit_E815.py','render_E815.py']:t=re.sub(r'(!=|==|<)16(?!\d)',lambda m:m[1]+'9',t)
    if name=='audit_E815.py':t=t.replace("'PARTIAL_OR_UNKNOWN'","'PRECEDING_RULES_PARTIAL_OR_UNKNOWN'").replace('identity_anchors=anchors','rule_anchors=anchors').replace('identity_decision.json','rule_decision.json').replace('E817_qualification_v2','E817_qualification_v1')
    with (R/'tools'/name.replace('E815','E817')).open('x',encoding='utf8') as f:f.write(t)
t=(R/'tools/qualify_E815_driver_v2.py').read_text(encoding='utf8').replace('E815','E817').replace('qualification_v2','qualification').replace(old,new).replace('[300,420]','[1620,1740]').replace('[1860,1980]','[1740,1860]').replace('fresh105page16schedule','fresh105page9schedule')
a=t.index('# Additional single-opening-leaf identity controls');b=t.index('saved=(io.R',a)
t=t[:a]+'''# Numbered rule-literal inventory controls, not author/edition identity.
literals=[dict(text='Fixture Rule'+str(i),role='RULE_'+str(i),confidence='HIGH') for i in range(1,5)]
fields={str(i):dict(PDF_page=89,literal_index=i-1,value='Fixture Rule'+str(i)) for i in range(1,5)}
obs=[dict(PDF_page=i,view_status='COMPLETE',visible_literals=copy.deepcopy(literals)) for i in [89,90,98]]
for mode in ['valid','missing','medium','cross_leaf','outside_window','wrong_value','wrong_role','bool_index','wrong_page','missing_page','incomplete_page']:
 oo=copy.deepcopy(obs);dd=dict(rule_fields=copy.deepcopy(fields))
 if mode=='missing':dd['rule_fields']['4']=None
 elif mode=='medium':oo[0]['visible_literals'][3]['confidence']='MEDIUM'
 elif mode=='cross_leaf':dd['rule_fields']['4']['PDF_page']=90
 elif mode=='outside_window':
  for f in dd['rule_fields'].values():f['PDF_page']=98
 elif mode=='wrong_value':dd['rule_fields']['4']['value']='other'
 elif mode=='wrong_role':oo[0]['visible_literals'][1]['role']='OTHER'
 elif mode=='bool_index':dd['rule_fields']['1']['literal_index']=True
 elif mode=='wrong_page':dd['rule_fields']['1']['PDF_page']=True
 elif mode=='missing_page':dd['rule_fields']['4']['PDF_page']=99
 elif mode=='incomplete_page':oo[0]['view_status']='TRUNCATED'
 values=[]
 for module in [p,q]:
  try:values.append(module.identity(oo,dd))
  except (AssertionError,ValueError,KeyError):values.append('REJECT')
 assert values[0]==values[1],(mode,values)
 if mode in ['valid','cross_leaf']:assert values[0][0]=='FOUR_PRECEDING_RULES_LOCATED'
 elif mode in ['missing','medium','outside_window','incomplete_page']:assert values[0][0]=='PRECEDING_RULES_PARTIAL_OR_UNKNOWN'
 else:assert values[0]=='REJECT'
 cases.append('four-rule-locator-'+mode)

'''+t[b:]
t=t.replace("literals=[dict(text='Fixture Title',role='WORK_TITLE',confidence='HIGH'),dict(text='Fixture Author',role='AUTHOR',confidence='HIGH'),dict(text='1900',role='DATE',confidence='HIGH')] if i==1 else []","literals=[dict(text='Fixture Rule'+str(k),role='RULE_'+str(k),confidence='HIGH') for k in range(1,5)] if i==89 else []")
t=re.sub(r"\bi==8(?!\d)","i==92",t).replace('last_PDF_page=8','last_PDF_page=92')
t=t.replace("fields={k:dict(PDF_page=1,literal_index=j,value=t) for k,j,t in [('title',0,'Fixture Title'),('author',1,'Fixture Author'),('date',2,'1900')]}","fields={str(k):dict(PDF_page=89,literal_index=k-1,value='Fixture Rule'+str(k)) for k in range(1,5)}")
t=t.replace("fields['date']=None","fields['4']=None").replace('identity_fields=fields','rule_fields=fields').replace('identity_decision.json','rule_decision.json').replace("'PARTIAL_OR_UNKNOWN'","'PRECEDING_RULES_PARTIAL_OR_UNKNOWN'").replace("'PRINTED_IDENTITY_SUPPORTED'","'FOUR_PRECEDING_RULES_LOCATED'")
t=t.replace("'E817_qualification'","'E817_qualification_v1'")
with (R/'tools/qualify_E817_driver.py').open('x',encoding='utf8') as f:f.write(t)
print('E817 derived code written; qualification remains unexecuted/source unopened.')
