from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E808_contract.py','E808_reference.py','E808_geometry.py','E808_render_process.py','E808_io.py','audit_E808.py','run_E808_geometry.py','run_E808_geometry_audit.py','run_E808_pre_view.py','run_E808_final.py','prepare_E808_next_view.py','freeze_E808.py','qualify_E808.py','qualify_E808_driver.py','render_E808.py','record_E808_observation.py']
for old in names:
 s=(R/'tools'/old).read_text().replace('E808','E809').replace('[21,22,23,24,25,26,27,28,29,30,31,32]','[33,34,35,36,37,38,39,40,41,42,43,44,45]').replace('[20,21,22,23,24,25,26,27,28,29,30,31]','[32,33,34,35,36,37,38,39,40,41,42,43,44]').replace('[[21,26],[27,32]]','[[33,38],[39,45]]').replace('twelve fixed pages','thirteen fixed pages')
 if old=='freeze_E808.py':s=s.replace("registration_commit='ed7379e5b'","registration_commit='0e7907e21'")
 if old=='qualify_E808_driver.py':s=s.replace('i==26','i==38').replace('last_PDF_page=26','last_PDF_page=38').replace('[600,720]','[780,900]').replace('[885,765]','[960,1080]')
 if old in ['render_E808.py','audit_E808.py']:s=s.replace('!=12','!=13').replace('==12','==13').replace('<12','<13')
 with (R/'tools'/old.replace('E808','E809')).open('x',encoding='utf8') as f:f.write(s)
