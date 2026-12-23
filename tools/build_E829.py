"""Exact registered schedule/key derivative; no historical source access."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E824_io.py','E824_contract.py','E824_reference.py','E824_geometry.py','E824_render_process.py','E824_identity.py','E824_identity_reference.py','audit_E824.py','run_E824_geometry.py','run_E824_geometry_audit.py','run_E824_pre_view.py','run_E824_final.py','prepare_E824_next_view.py','render_E824.py','record_E824_observation.py','qualify_E824.py','qualify_E824_driver.py','freeze_E824.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E824','E829')
 replacements=[('[29,30,31,32,33,34,35,36]','[37,38,39,40,41,42,43,44]'),('[28,29,30,31,32,33,34,35]','[36,37,38,39,40,41,42,43]'),('[[29,32],[33,36]]','[[37,40],[41,44]]'),("29<=o['PDF_page']<=36","37<=o['PDF_page']<=44"),("page['PDF_page']<29 or page['PDF_page']>36","page['PDF_page']<37 or page['PDF_page']>44"),('[720,840]','[840,960]'),('[945,825]','[1065,945]'),('for i in [29,30,37]','for i in [37,38,45]'),("['PDF_page']=37","['PDF_page']=45"),("['PDF_page']=30","['PDF_page']=38"),('PDF_page=29,literal_index','PDF_page=37,literal_index'),('if i==29 else []','if i==37 else []'),("i==32 else 'COMPLETE'","i==37 else 'COMPLETE'"),("i==32:","i==37:"),('last_PDF_page=32','last_PDF_page=37'),('E829_WILLIS_WORD_COMPOSITION_PROTOCOL.md','E829_WILLIS_DEFECTIVE_NOTE_CONTINUATION_PROTOCOL.md'),("registration_commit='958890af5'","registration_commit='ad6c33f17'")]
 for a,b in replacements:s=s.replace(a,b)
 for a,b in [('ONE_SYLLABLE_RULE','OMISSION_RULE'),('WORKED_EXAMPLES','WORKED_EXAMPLE'),('MULTISYLLABLE_RULE','RECOVERY_CONDITION'),('COMPOSITION_CONSTRAINT','LIMITATION_OR_CHOICE')]:s=s.replace("'"+a+"'","'"+b+"'")
 if name=='qualify_E824_driver.py':
  s=s.replace('complete_positions','complete_records').replace('partial_positions','partial_records')
  s=s.replace("if mode=='partial_records' else 'FOUR_INSTRUCTION_RECORDS_LOCATED'","if mode in ['partial_records','partial_view'] else 'FOUR_INSTRUCTION_RECORDS_LOCATED'")
  s=s.replace("if mode=='premature_final':\n            try:audit.final()","if mode=='premature_final':\n            io.local(io.BASE+'/observations').mkdir()\n            io.write(io.BASE+'/observations/37_view_intent.json',dict(utc=io.now(),**pre['pages'][0],synthetic_intent=True))\n            try:audit.final()")
  s=s.replace('except FileNotFoundError:pass','except (FileNotFoundError,AssertionError):pass')
 if name in ['audit_E824.py','render_E824.py','qualify_E824_driver.py']:assert '167772160' in s and '97772160' not in s
 (R/'tools'/name.replace('E824','E829')).open('xb').write(s.encode('utf8'))
print('E829 exact37–44/key derivative created; original caps and216dpi preserved.')
