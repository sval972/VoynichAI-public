"""Exact schedule/key derivative of qualified E822; no source access."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E822_io.py','E822_contract.py','E822_reference.py','E822_geometry.py','E822_render_process.py','E822_identity.py','E822_identity_reference.py','audit_E822.py','run_E822_geometry.py','run_E822_geometry_audit.py','run_E822_pre_view.py','run_E822_final.py','prepare_E822_next_view.py','render_E822.py','record_E822_observation.py','qualify_E822.py','qualify_E822_driver.py','freeze_E822.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E822','E824')
 replacements=[('[21,22,23,24,25,26,27,28]','[29,30,31,32,33,34,35,36]'),('[20,21,22,23,24,25,26,27]','[28,29,30,31,32,33,34,35]'),('[[21,24],[25,28]]','[[29,32],[33,36]]'),('21<=o[\'PDF_page\']<=28','29<=o[\'PDF_page\']<=36'),("page['PDF_page']<21 or page['PDF_page']>28","page['PDF_page']<29 or page['PDF_page']>36"),('[600,720]','[720,840]'),('[825,705]','[945,825]'),('for i in [21,22,29]','for i in [29,30,37]'),("['PDF_page']=29","['PDF_page']=37"),("['PDF_page']=22","['PDF_page']=30"),('PDF_page=21,literal_index','PDF_page=29,literal_index'),('if i==21 else []','if i==29 else []'),("i==24 else 'COMPLETE'","i==32 else 'COMPLETE'"),("i==24:","i==32:"),('last_PDF_page=24','last_PDF_page=32'),('E824_WILLIS_OMISSION_RULES_PROTOCOL.md','E824_WILLIS_WORD_COMPOSITION_PROTOCOL.md'),("registration_commit='a3a9cce60'","registration_commit='958890af5'")]
 for a,b in replacements:s=s.replace(a,b)
 for a,b in [('CHANGED','ONE_SYLLABLE_RULE'),('VOWEL_OMISSION','WORKED_EXAMPLES'),('CONSONANT_OMISSION','MULTISYLLABLE_RULE'),('UNDERSTOOD','COMPOSITION_CONSTRAINT')]:s=s.replace("'"+a+"'","'"+b+"'")
 if name=='E822_io.py':s=s.replace('read_text())',"read_text(encoding='utf8'))")
 if name in ['audit_E822.py','render_E822.py','qualify_E822_driver.py']:assert '167772160' in s and '97772160' not in s
 (R/'tools'/name.replace('E822','E824')).open('xb').write(s.encode('utf8'))
print('E824 exact schedule/key derivative created; caps unchanged, source unaccessed.')
