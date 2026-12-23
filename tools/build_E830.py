"""Registered exact derivative with prospective guard gate; no historical access."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E829_io.py','E829_contract.py','E829_reference.py','E829_geometry.py','E829_render_process.py','E829_identity.py','E829_identity_reference.py','audit_E829.py','run_E829_geometry.py','run_E829_geometry_audit.py','run_E829_pre_view.py','run_E829_final.py','prepare_E829_next_view.py','render_E829.py','record_E829_observation.py','qualify_E829.py','qualify_E829_driver.py','freeze_E829.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E829','E830')
 for a,b in [('[37,38,39,40,41,42,43,44]','[45,46,47,48,49,50,51,52]'),('[36,37,38,39,40,41,42,43]','[44,45,46,47,48,49,50,51]'),('[[37,40],[41,44]]','[[45,48],[49,52]]'),("37<=o['PDF_page']<=44","45<=o['PDF_page']<=52"),("page['PDF_page']<37 or page['PDF_page']>44","page['PDF_page']<45 or page['PDF_page']>52"),('[840,960]','[960,1080]'),('[1065,945]','[1185,1065]'),('for i in [37,38,45]','for i in [45,46,53]'),("['PDF_page']=45","['PDF_page']=53"),("['PDF_page']=38","['PDF_page']=46"),('PDF_page=37,literal_index','PDF_page=45,literal_index'),('if i==37 else []','if i==45 else []'),("i==37 else 'COMPLETE'","i==45 else 'COMPLETE'"),('i==37:','i==45:'),('last_PDF_page=37','last_PDF_page=45'),("observations/37_view_intent.json","observations/45_view_intent.json"),('E830_WILLIS_DEFECTIVE_NOTE_CONTINUATION_PROTOCOL.md','E830_WILLIS_TWO_LETTER_CONTINUATION_PROTOCOL.md'),("registration_commit='ad6c33f17'","registration_commit='cef3a227a'")]:s=s.replace(a,b)
 s=s.replace("'OMISSION_RULE'","'FIRST_LAST_RULE'")
 if name=='qualify_E829_driver.py':
  block='''from tools.E830_preflight import validate
rr=dict(utc='2026-01-01T00:00:01+00:00')
rg=dict(script='tools/prepare_E830_registration.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-01-01T00:00:00+00:00',finished_utc='2026-01-01T00:00:02+00:00')
qg=dict(script='tools/qualify_E830.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-01-01T00:00:03+00:00',finished_utc='2026-01-01T00:00:04+00:00')
for mode in ['valid','missing_registration','missing_qualification','dirty_registration','dirty_qualification','wrong_registration_script','wrong_qualification_script','nonzero','boolean','outside_time','qualification_before_registration']:
 a,b,c=copy.deepcopy((rr,rg,qg))
 if mode=='missing_registration':b=None
 elif mode=='missing_qualification':c=None
 elif mode=='dirty_registration':b['storage_events']=[dict(id=154)]
 elif mode=='dirty_qualification':c['stop_reason']='STOP'
 elif mode=='wrong_registration_script':b['script']='OTHER'
 elif mode=='wrong_qualification_script':c['script']='OTHER'
 elif mode=='nonzero':b['worker_returncode']=1
 elif mode=='boolean':b['worker_returncode']=False
 elif mode=='outside_time':a['utc']='2026-01-01T00:00:05+00:00'
 elif mode=='qualification_before_registration':c['started_utc']='2025-12-31T23:59:59+00:00'
 try:validate(a,b,c)
 except AssertionError:assert mode!='valid'
 else:assert mode=='valid'
 cases.append('prospective-preflight-'+mode)
'''
  s=s.replace("for path in R.glob('tools/*E830*.py'):",block+"for path in R.glob('tools/*E830*.py'):")
 if name=='freeze_E829.py':
  s=s.replace("q=io.read(io.BASE+'/qualification.json');","from tools.E830_preflight import preflight\nassert preflight(R,io.read('data/metadata/E830_preregistration.json'))\nq=io.read(io.BASE+'/qualification.json');")
  s=s.replace("paths += [p.relative_to(R)","paths += ['logs/storage_resume_2026_10_03/E830_registration_v1'+suffix for suffix in ['.log','_guard.json']]\npaths += [p.relative_to(R)")
 if name in ['audit_E829.py','render_E829.py','qualify_E829_driver.py']:assert '167772160' in s and '97772160' not in s
 (R/'tools'/name.replace('E829','E830')).open('xb').write(s.encode('utf8'))
print('E830 exact45–52 derivative with prospective guard preflight written.')
