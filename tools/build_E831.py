"""Exact registered derivative of qualified E830; no historical source access."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E830_io.py','E830_contract.py','E830_reference.py','E830_geometry.py','E830_render_process.py','E830_identity.py','E830_identity_reference.py','E830_preflight.py','audit_E830.py','run_E830_geometry.py','run_E830_geometry_audit.py','run_E830_pre_view.py','run_E830_final.py','prepare_E830_next_view.py','render_E830.py','record_E830_observation.py','qualify_E830.py','qualify_E830_driver.py','freeze_E830.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E830','E831')
 for a,b in [('[45,46,47,48,49,50,51,52]','[53,54,55,56,57,58,59,60]'),('[44,45,46,47,48,49,50,51]','[52,53,54,55,56,57,58,59]'),('[[45,48],[49,52]]','[[53,56],[57,60]]'),("45<=o['PDF_page']<=52","53<=o['PDF_page']<=60"),("page['PDF_page']<45 or page['PDF_page']>52","page['PDF_page']<53 or page['PDF_page']>60"),('[960,1080]','[1080,1200]'),('[1185,1065]','[1305,1185]'),('for i in [45,46,53]','for i in [53,54,61]'),("['PDF_page']=53","['PDF_page']=61"),("['PDF_page']=46","['PDF_page']=54"),('PDF_page=45,literal_index','PDF_page=53,literal_index'),('if i==45 else []','if i==53 else []'),("i==45 else 'COMPLETE'","i==53 else 'COMPLETE'"),('i==45:','i==53:'),('last_PDF_page=45','last_PDF_page=53'),('observations/45_view_intent.json','observations/53_view_intent.json'),('E831_WILLIS_TWO_LETTER_CONTINUATION_PROTOCOL.md','E831_WILLIS_GROUPING_DISTINCTION_PROTOCOL.md'),("registration_commit='cef3a227a'","registration_commit='924985aac'")]:s=s.replace(a,b)
 s=s.replace("'FIRST_LAST_RULE'","'GROUPING_RULE'").replace("'RECOVERY_CONDITION'","'DISTINCTION_RULE'")
 if name in ['audit_E830.py','render_E830.py','qualify_E830_driver.py']:assert '167772160' in s and '97772160' not in s
 (R/'tools'/name.replace('E830','E831')).open('xb').write(s.encode('utf8'))
print('E831 exact53–60/key derivative; prospective guard preflight retained.')
