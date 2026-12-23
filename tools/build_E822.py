"""Exact eight-page derivative; registered resource caps remain unchanged."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[1]
old='[9,10,11,12,13,14,15,16,17,18,19,20]';new='[21,22,23,24,25,26,27,28]'
names=['E820_io.py','E820_contract.py','E820_reference.py','E820_geometry.py','E820_render_process.py','audit_E820.py','run_E820_geometry.py','run_E820_geometry_audit.py','run_E820_pre_view.py','run_E820_final.py','prepare_E820_next_view.py','render_E820.py','record_E820_observation.py','qualify_E820.py','freeze_E820.py']
for name in names:
 t=(R/'tools'/name).read_text(encoding='utf8').replace('E820','E822').replace(old,new).replace('[8,9,10,11,12,13,14,15,16,17,18,19]','[20,21,22,23,24,25,26,27]').replace('[[9,14],[15,20]]','[[21,24],[25,28]]')
 t=t.replace('twelve fixed pages','eight fixed pages').replace('ALL_TWELVE','ALL_EIGHT')
 if name in ['audit_E820.py','render_E820.py']:t=re.sub(r'(!=|==|<)12(?!\d)',lambda m:m[1]+'8',t)
 if name=='audit_E820.py':t=t.replace('PLACES_PARTIAL_OR_UNKNOWN','INSTRUCTIONS_PARTIAL_OR_UNKNOWN').replace('position_anchors=anchors','instruction_anchors=anchors').replace('position_decision.json','instruction_decision.json')
 if name=='freeze_E820.py':t=t.replace('E822_WILLIS_VOWEL_PLACES_PROTOCOL.md','E822_WILLIS_OMISSION_RULES_PROTOCOL.md').replace("registration_commit='2a7ce614e'","registration_commit='a3a9cce60'")
 if name in ['audit_E820.py','render_E820.py']:assert '167772160' in t and '97772160' not in t
 (R/'tools'/name.replace('E820','E822')).open('xb').write(t.encode('utf8'))
t=(R/'tools/qualify_E820_driver.py').read_text(encoding='utf8').replace('E820','E822').replace(old,new).replace('[420,540]','[600,720]').replace('[705,585]','[825,705]').replace('fresh105page12schedule','fresh105page8schedule')
t=t.replace("keys=['A','E','I','O','u']","keys=['CHANGED','VOWEL_OMISSION','CONSONANT_OMISSION','UNDERSTOOD']").replace("'PLACE_'+k","'RULE_'+k").replace("'Fixture Place'+k","'Fixture Rule'+k").replace('position_description','rule_summary').replace('fixture position ','fixture instruction ').replace('position_fields','instruction_fields').replace('position_decision.json','instruction_decision.json').replace('PLACES_PARTIAL_OR_UNKNOWN','INSTRUCTIONS_PARTIAL_OR_UNKNOWN').replace('FIVE_PLACE_RECORDS_LOCATED','FOUR_INSTRUCTION_RECORDS_LOCATED')
t=t.replace('PDF_page=9,literal_index','PDF_page=21,literal_index').replace('for i in [9,10,21]','for i in [21,22,29]').replace("['u']","['UNDERSTOOD']").replace("['A']","['CHANGED']").replace("['PDF_page']=10","['PDF_page']=22").replace("['PDF_page']=21","['PDF_page']=29").replace("literals'][4]","literals'][3]")
t=t.replace("if i==9 else []","if i==21 else []").replace("for k in ['A','E','I','O','u']","for k in ['CHANGED','VOWEL_OMISSION','CONSONANT_OMISSION','UNDERSTOOD']").replace("enumerate(['A','E','I','O','u'])","enumerate(['CHANGED','VOWEL_OMISSION','CONSONANT_OMISSION','UNDERSTOOD'])")
t=re.sub(r'\bi==14(?!\d)','i==24',t).replace('last_PDF_page=14','last_PDF_page=24')
assert '167772160' in t and '97772160' not in t and 'i==21 else []' in t and 'last_PDF_page=24' in t
(R/'tools/qualify_E822_driver.py').open('xb').write(t.encode('utf8'))
print('Built exact E822 schedule and instruction-gate adapters; no source access.')
