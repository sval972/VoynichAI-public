from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E807_contract.py','E807_reference.py','E807_geometry.py','E807_render_process.py','E807_io.py','audit_E807.py','run_E807_geometry.py','run_E807_geometry_audit.py','run_E807_pre_view.py','run_E807_final.py','prepare_E807_next_view.py','freeze_E807.py','qualify_E807.py','qualify_E807_driver.py','render_E807.py','record_E807_observation.py']
for old in names:
 s=(R/'tools'/old).read_text().replace('E807','E808').replace('[9,10,11,12,13,14,15,16,17,18,19,20]','[21,22,23,24,25,26,27,28,29,30,31,32]').replace('[8,9,10,11,12,13,14,15,16,17,18,19]','[20,21,22,23,24,25,26,27,28,29,30,31]').replace('[[9,14],[15,20]]','[[21,26],[27,32]]').replace('eight fixed pages at216dpi','twelve fixed pages at216dpi')
 if old=='freeze_E807.py':s=s.replace("registration_commit='97c24e6ed'","registration_commit='ed7379e5b'")
 if old=='qualify_E807_driver.py':s=s.replace('i==14','i==26').replace('last_PDF_page=14','last_PDF_page=26').replace("[420,540]","[600,720]").replace('[705,585]','[885,765]')
 with (R/'tools'/old.replace('E807','E808')).open('x',encoding='utf8') as f:f.write(s)
