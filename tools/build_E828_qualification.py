"""Build the source-free driver before qualification; no historical PDF access."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[1]
s=(R/'tools/qualify_E824_driver.py').read_text(encoding='utf8').replace('E824','E828')
s=s.replace('[29,30,31,32,33,34,35,36]','[16,31]').replace('[720,840]','[1195,973]').replace('[945,825]','[1389,1612]').replace('fresh105page8schedule','fresh105page2schedule')
s=re.sub(r'\b216\b','400',s)
s=s.replace('[dict(pixels=[100,140])]*8','[dict(pixels=[100,140])]*2').replace('[dict(pixels=[10000,10000])]*8','[dict(pixels=[10000,10000])]*2')
a=s.index('# Five documentary');b=s.index('saved=',a)
s=s[:a]+'''# Six synthetic records; no historical observations in these fixtures.
keys=['A','R','M','S','ARE','ARME']
def synthetic_literals():
 return [dict(text=k if j<4 else k.lower(),role=('RECORD_FORM_' if j<4 else 'RECORD_WORD_')+k,confidence='HIGH') for j,k in enumerate(keys)]
def synthetic_fields():
 return {k:dict(PDF_page=16 if j<4 else 31,literal_index=j,value=k if j<4 else k.lower(),description='SYNTHETIC record '+k,relation_confidence='HIGH',basis='PRINTED_ALPHABET_ROW' if j<4 else 'PRINTED_EXAMPLE_GROUP') for j,k in enumerate(keys)}
obs=[dict(PDF_page=i,view_status='COMPLETE',visible_literals=synthetic_literals()) for i in [16,31,17]]
for mode in ['valid','missing','medium','medium_relation','empty_description','wrong_basis','cross_leaf','outside_window','wrong_value','wrong_role','bool_index','bool_page','missing_page','incomplete_page','missing_key','form_case_alias']:
 oo=copy.deepcopy(obs);dd=dict(source_records=synthetic_fields())
 if mode=='missing':dd['source_records']['ARME']=None
 elif mode=='medium':oo[1]['visible_literals'][5]['confidence']='MEDIUM'
 elif mode=='medium_relation':dd['source_records']['ARME']['relation_confidence']='MEDIUM'
 elif mode=='empty_description':dd['source_records']['ARME']['description']=' '
 elif mode=='wrong_basis':dd['source_records']['ARME']['basis']='PRINTED_ALPHABET_ROW'
 elif mode=='cross_leaf':dd['source_records']['ARME']['PDF_page']=16
 elif mode=='outside_window':dd['source_records']['ARME']['PDF_page']=17
 elif mode=='wrong_value':dd['source_records']['ARME']['value']='other'
 elif mode=='wrong_role':oo[1]['visible_literals'][5]['role']='OTHER'
 elif mode=='bool_index':dd['source_records']['A']['literal_index']=True
 elif mode=='bool_page':dd['source_records']['A']['PDF_page']=True
 elif mode=='missing_page':dd['source_records']['ARME']['PDF_page']=99
 elif mode=='incomplete_page':oo[1]['view_status']='TRUNCATED'
 elif mode=='missing_key':del dd['source_records']['ARME']
 elif mode=='form_case_alias':
  for j,k in enumerate(keys[:4]):oo[0]['visible_literals'][j]['text']=k.lower();dd['source_records'][k]['value']=k.lower()
 values=[]
 for module in [p,q]:
  try:values.append(module.identity(oo,dd))
  except (AssertionError,ValueError,KeyError):values.append('REJECT')
 assert values[0]==values[1],(mode,values)
 if mode in ['valid','form_case_alias']:assert values[0][0]=='FOUR_FORMS_TWO_PREFIX_ASSOCIATIONS_LOCATED'
 elif mode in ['missing','medium','medium_relation','empty_description','cross_leaf','outside_window','incomplete_page']:assert values[0][0]=='FORMS_OR_PREFIX_LINKS_PARTIAL_OR_UNKNOWN'
 else:assert values[0]=='REJECT'
 cases.append('six-record-'+mode)

'''+s[b:]
s=s.replace('complete_positions','complete_records').replace('partial_positions','partial_records')
a=s.index("literals=[dict(text='Fixture Rule'")
b=s.index("        for tag in",a)
s=s[:a]+'''literals=synthetic_literals()
                    obs=dict(utc=io.now(),**row,view_status='TRUNCATED' if mode=='partial_view' and i==16 else 'COMPLETE',printed_page_labels=[],visible_literals=literals,observations=[],inferences=[],unknowns=[],single_full_page_view_attested=True,tool_operation='view_image original',synthetic_record_no_actual_image_view=True);io.write(o+f'/{i:02}_observation.json',obs)
                    if mode=='partial_view' and i==16:
                        io.write(o+'/stop.json',dict(utc=io.now(),reason='INCOMPLETE_VIEW_NO_RETRY',last_PDF_page=16));break
                fields=synthetic_fields()
                if mode=='partial_records':fields['ARME']=None
                if mode=='partial_view':fields['ARE']=None;fields['ARME']=None
                io.write(o+'/source_record_decision.json',dict(utc=io.now(),source_records=fields,P1='FORMS_OR_PREFIX_LINKS_PARTIAL_OR_UNKNOWN' if mode in ['partial_records','partial_view'] else 'FOUR_FORMS_TWO_PREFIX_ASSOCIATIONS_LOCATED',P2='PARTIAL' if mode=='partial_view' else 'FIXED_WINDOW_READING_ONLY'))
'''+s[b:]
assert '167772160' in s and '97772160' not in s and 'Fixture Rule' not in s
(R/'tools/qualify_E828_driver.py').open('xb').write(s.encode('utf8'))
print('E828 source-free driver written exclusively.')
