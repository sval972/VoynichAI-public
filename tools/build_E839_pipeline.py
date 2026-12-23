"""Fixed eight-page modern-PDF derivative; E835 remains frozen unchanged."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[1]
names=['E835_io.py','E835_contract.py','E835_reference.py','E835_geometry.py','E835_render_process.py','E835_identity.py','E835_identity_reference.py','E835_preflight.py','audit_E835.py','run_E835_geometry.py','run_E835_geometry_audit.py','run_E835_pre_view.py','run_E835_final.py','prepare_E835_next_view.py','render_E835.py','record_E835_observation.py','qualify_E835.py','qualify_E835_driver.py','freeze_E835.py']
changes=[('[77,78,79,80,81,82,83,84,85,86,87,88]','[1,2,3,4,5,6,7,8]'),('[76,77,78,79,80,81,82,83,84,85,86,87]','[0,1,2,3,4,5,6,7]'),('[[77,82],[83,88]]','[[1,4],[5,8]]'),('[1440,1560]','[200,280]'),('[1725,1605]','[270,350]'),('r.is_encrypted or len(r.pages)!=105','r.is_encrypted or not 8<=len(r.pages)<=200'),('reader.is_encrypted or len(reader.pages)!=105','reader.is_encrypted or not 8<=len(reader.pages)<=200'),('w*3','w*2'),('h*3','h*2'),('math.ceil(3*w)','math.ceil(2*w)'),('math.ceil(3*h)','math.ceil(2*h)'),('24000000','6000000'),('402653184','134217728'),('384*1024*1024','128*1024*1024'),('167772160','67108864'),('420','240'),('180','90'),('216','144'),("SOURCE='data/raw/external_methods/E814/01_entity.bin'","SOURCE='data/raw/external_methods/E838/00_entity.bin'"),('E839_WILLIS_SECRET_ASSIGNMENT_PROTOCOL.md','E839_PASTICHE_OPENING_METHOD_REVIEW_PROTOCOL.md'),("registration_commit='f43576166'","registration_commit='bb43699c9'"),('ASSIGNMENT_RULE','EVENT_DEFINITION'),('WORKED_EXAMPLE','REFERENCE_DISTRIBUTION'),('SCOPE_OR_BOUNDARY','SELECTION_POLICY'),('LIMITATION_OR_CHOICE','ALTERNATIVE_OR_LIMITATION'),('FOUR_INSTRUCTION_RECORDS_LOCATED','FOUR_METHOD_RECORDS_LOCATED'),('INSTRUCTIONS_PARTIAL_OR_UNKNOWN','METHOD_RECORDS_PARTIAL_OR_UNKNOWN'),('FULL_ENCODER_NOT_READY_FOR_IMPLEMENTATION','NATIVE_METHOD_NOT_READY'),('no_original_manuscript_or_native_or_protected_body=True','no_local_native_or_protected_body_request=True,public_native_examples_incidental_quarantined=True')]
for name in names:
 s=(R/'tools'/name).read_text().replace('E835','E839')
 for a,b in changes:s=s.replace(a,b)
 for old,new in [(77,1),(78,2),(88,8),(89,9),(12,8)]:s=re.sub(r'\b'+str(old)+r'\b',str(new),s)
 if name=='qualify_E835_driver.py':
  s=s.replace('[270,350]','[350,270]').replace('fresh105page12schedule','fresh105page8schedule').replace('(list(range(1,9)),144,False)','(list(range(1,9)),96,False)')
  s=s.replace("for path in R.glob('tools/*E839*.py'):","from tools.qualify_E839_extra import extra\ncases.extend(extra(R/OUT))\nfor path in R.glob('tools/*E839*.py'):")
 if name=='audit_E835.py':
  s=s.replace('from tools.E839_identity_reference import identity','from tools.E839_identity_reference import identity\nfrom tools.E839_printed_reference import printed_identity')
  s=s.replace("pages_viewed=[x['PDF_page'] for x in observations]","printed_identity=printed_identity(observations),pages_viewed=[x['PDF_page'] for x in observations]")
 with (R/'tools'/name.replace('E835','E839')).open('x',encoding='utf8') as f:f.write(s)
print('E839 eight-page/144dpi scaffold generated; no source parsing or render.')
