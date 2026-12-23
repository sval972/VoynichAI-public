"""Registered twelve-page/key derivative; original E833 code remains frozen."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E833_io.py','E833_contract.py','E833_reference.py','E833_geometry.py','E833_render_process.py','E833_identity.py','E833_identity_reference.py','E833_preflight.py','audit_E833.py','run_E833_geometry.py','run_E833_geometry_audit.py','run_E833_pre_view.py','run_E833_final.py','prepare_E833_next_view.py','render_E833.py','record_E833_observation.py','qualify_E833.py','qualify_E833_driver.py','freeze_E833.py']
for name in names:
 s=(R/'tools'/name).read_text().replace('E833','E835')
 changes=[
 ('[69,70,71,72,73,74,75,76]','[77,78,79,80,81,82,83,84,85,86,87,88]'),
 ('[68,69,70,71,72,73,74,75]','[76,77,78,79,80,81,82,83,84,85,86,87]'),
 ('[[69,72],[73,76]]','[[77,82],[83,88]]'),
 ("69<=o['PDF_page']<=76","77<=o['PDF_page']<=88"),
 ("page['PDF_page']<69 or page['PDF_page']>76","page['PDF_page']<77 or page['PDF_page']>88"),
 ('[1320,1440]','[1440,1560]'),('[1545,1425]','[1725,1605]'),
 ('for i in [69,70,77]','for i in [77,78,89]'),
 ("['PDF_page']=77","['PDF_page']=89"),("['PDF_page']=70","['PDF_page']=78"),("['PDF_page']=69","['PDF_page']=77"),
 ('PDF_page=69,literal_index','PDF_page=77,literal_index'),('if i==69 else []','if i==77 else []'),("i==69 else 'COMPLETE'","i==77 else 'COMPLETE'"),('i==69:','i==77:'),('last_PDF_page=69','last_PDF_page=77'),('observations/69_view_intent.json','observations/77_view_intent.json'),
 ('E835_WILLIS_REPETITION_SCOPE_PROTOCOL.md','E835_WILLIS_SECRET_ASSIGNMENT_PROTOCOL.md'),("registration_commit='ab1670fa6'","registration_commit='f43576166'"),
 ('len(inv)!=8','len(inv)!=12'),('len(files)!=8','len(files)!=12'),('len(files)==8','len(files)==12'),("['files'])==8","['files'])==12"),('len(observations)<8','len(observations)<12'),('len(observations)==8','len(observations)==12'),(']*8',']*12'),('fresh105page8schedule','fresh105page12schedule')]
 for a,b in changes:s=s.replace(a,b)
 s=s.replace("'REPEAT_RULE'","'ASSIGNMENT_RULE'")
 (R/'tools'/name.replace('E833','E835')).open('xb').write(s.encode())
print('E835 twelve-page schedule/ranges/key derivative written; original caps retained.')
