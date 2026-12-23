"""Exact registered69–76/key derivative of qualified E832; no source reads."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E832_io.py','E832_contract.py','E832_reference.py','E832_geometry.py','E832_render_process.py','E832_identity.py','E832_identity_reference.py','E832_preflight.py','audit_E832.py','run_E832_geometry.py','run_E832_geometry_audit.py','run_E832_pre_view.py','run_E832_final.py','prepare_E832_next_view.py','render_E832.py','record_E832_observation.py','qualify_E832.py','qualify_E832_driver.py','freeze_E832.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E832','E833')
 for a,b in [('[61,62,63,64,65,66,67,68]','[69,70,71,72,73,74,75,76]'),('[60,61,62,63,64,65,66,67]','[68,69,70,71,72,73,74,75]'),('[[61,64],[65,68]]','[[69,72],[73,76]]'),("61<=o['PDF_page']<=68","69<=o['PDF_page']<=76"),("page['PDF_page']<61 or page['PDF_page']>68","page['PDF_page']<69 or page['PDF_page']>76"),('[1200,1320]','[1320,1440]'),('[1425,1305]','[1545,1425]'),('for i in [61,62,69]','for i in [69,70,77]'),("['PDF_page']=69","['PDF_page']=77"),("['PDF_page']=62","['PDF_page']=70"),('PDF_page=61,literal_index','PDF_page=69,literal_index'),('if i==61 else []','if i==69 else []'),("i==61 else 'COMPLETE'","i==69 else 'COMPLETE'"),('i==61:','i==69:'),('last_PDF_page=61','last_PDF_page=69'),('observations/61_view_intent.json','observations/69_view_intent.json'),('E833_WILLIS_LINE_INITIAL_REFERENCE_PROTOCOL.md','E833_WILLIS_REPETITION_SCOPE_PROTOCOL.md'),("registration_commit='e14c6d058'","registration_commit='ab1670fa6'")]:s=s.replace(a,b)
 s=s.replace("'LINE_INITIAL_RULE'","'REPEAT_RULE'").replace("'REFERENCE_RULE'","'SCOPE_OR_BOUNDARY'")
 if name in ['audit_E832.py','render_E832.py','qualify_E832_driver.py']:assert '167772160' in s and '97772160' not in s
 (R/'tools'/name.replace('E832','E833')).open('xb').write(s.encode('utf8'))
print('E833 exact69–76/key derivative written;216dpi/caps/preflight retained.')
