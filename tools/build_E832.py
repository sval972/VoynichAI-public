"""Exact registered61–68/key derivative of qualified E831; no source reads."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E831_io.py','E831_contract.py','E831_reference.py','E831_geometry.py','E831_render_process.py','E831_identity.py','E831_identity_reference.py','E831_preflight.py','audit_E831.py','run_E831_geometry.py','run_E831_geometry_audit.py','run_E831_pre_view.py','run_E831_final.py','prepare_E831_next_view.py','render_E831.py','record_E831_observation.py','qualify_E831.py','qualify_E831_driver.py','freeze_E831.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E831','E832')
 for a,b in [('[53,54,55,56,57,58,59,60]','[61,62,63,64,65,66,67,68]'),('[52,53,54,55,56,57,58,59]','[60,61,62,63,64,65,66,67]'),('[[53,56],[57,60]]','[[61,64],[65,68]]'),("53<=o['PDF_page']<=60","61<=o['PDF_page']<=68"),("page['PDF_page']<53 or page['PDF_page']>60","page['PDF_page']<61 or page['PDF_page']>68"),('[1080,1200]','[1200,1320]'),('[1305,1185]','[1425,1305]'),('for i in [53,54,61]','for i in [61,62,69]'),("['PDF_page']=61","['PDF_page']=69"),("['PDF_page']=54","['PDF_page']=62"),('PDF_page=53,literal_index','PDF_page=61,literal_index'),('if i==53 else []','if i==61 else []'),("i==53 else 'COMPLETE'","i==61 else 'COMPLETE'"),('i==53:','i==61:'),('last_PDF_page=53','last_PDF_page=61'),('observations/53_view_intent.json','observations/61_view_intent.json'),('E832_WILLIS_GROUPING_DISTINCTION_PROTOCOL.md','E832_WILLIS_LINE_INITIAL_REFERENCE_PROTOCOL.md'),("registration_commit='924985aac'","registration_commit='e14c6d058'")]:s=s.replace(a,b)
 s=s.replace("'GROUPING_RULE'","'LINE_INITIAL_RULE'").replace("'DISTINCTION_RULE'","'REFERENCE_RULE'")
 if name in ['audit_E831.py','render_E831.py','qualify_E831_driver.py']:assert '167772160' in s and '97772160' not in s
 (R/'tools'/name.replace('E831','E832')).open('xb').write(s.encode('utf8'))
print('E832 exact61–68 derivative written;216dpi/caps/preflight unchanged.')
