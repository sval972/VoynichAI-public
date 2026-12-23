"""Scoped literal substitutions only; preserve geometry/PNG/math constants."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for stem in ['identity','identity_reference']:
 s=(R/'tools'/str('E839_'+stem+'_v3.py')).read_text().replace('E839','E841').replace("1<=o['PDF_page']<=8","25<=o['PDF_page']<=30").replace("page['PDF_page']<1 or page['PDF_page']>8","page['PDF_page']<25 or page['PDF_page']>30")
 s=s.replace("['DIRECT_PROSE','LABELLED_DIAGRAM']","['DIRECT_PROSE','LABELLED_DIAGRAM','DISPLAYED_EQUATION']").replace("('DIRECT_PROSE','LABELLED_DIAGRAM')","('DIRECT_PROSE','LABELLED_DIAGRAM','DISPLAYED_EQUATION')")
 (R/'tools'/str('E841_'+stem+'.py')).open('x',encoding='utf8').write(s)
names=['E839_io_v3.py','E839_render_process_v3.py','E839_preflight_v4.py','audit_E839_v4.py','run_E839_geometry_v3.py','run_E839_geometry_audit_v4.py','run_E839_pre_view_v4.py','run_E839_final_v4.py','prepare_E839_next_view_v3.py','render_E839_v3.py','record_E839_observation_v3.py','qualify_E839_v4.py']
changes=[('[1,2,3,4,5,6,7,8]','[25,26,27,28,29,30]'),('[[1,4],[5,8]]','[[25,27],[28,30]]'),('len(inv)!=8','len(inv)!=6'),('len(files)!=8','len(files)!=6'),('len(files)==8','len(files)==6'),("['files'])==8","['files'])==6"),('len(observations)<8','len(observations)<6'),('len(observations)==8','len(observations)==6')]
for name in names:
 s=(R/'tools'/name).read_text().replace('E839','E841').replace('E841_qualification_v4','E841_qualification_v1').replace('_v3','').replace('_v4','')
 for old,new in changes:s=s.replace(old,new)
 if name=='E839_io_v3.py':s=s.replace('def verify():','def verify():\n    from tools.E841_source_identity import verify_prior\n    verify_prior(R,read("data/metadata/E841_preregistration.json"))')
 if name=='audit_E839_v4.py':
  s=s.replace('from tools.E841_printed_reference import printed_identity\n','')
  old="r=read('data/metadata/E841_preregistration.json');assert schedule(r['fixed_PDF_pages'],r['DPI']) and sha(r['source_path'])==r['source_sha256'];return result,r"
  new="r=read('data/metadata/E841_preregistration.json');assert schedule(r['fixed_PDF_pages'],r['DPI']) and sha(r['source_path'])==r['source_sha256'];p=r['prior_identity'];assert (R/p['audit_path']).resolve().is_relative_to(R) and sha(p['audit_path'])==p['audit_sha256'];a=read(p['audit_path']);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['source_sha256']==p['source_sha256']==r['source_sha256'] and a['printed_identity']['status']==p['status']=='PRINTED_TITLE_AUTHOR_AGREEMENT_ONLY';return result,r"
  assert old in s;s=s.replace(old,new).replace("d['printed_identity']==printed_identity(observations)","d['source_identity_reference']==reg['prior_identity']").replace('printed_identity=printed_identity(observations)',"source_identity_reference=reg['prior_identity']")
 dest=name.replace('E839','E841').replace('_v3','').replace('_v4','');(R/'tools'/dest).open('x',encoding='utf8').write(s)
print('E841 exact six-page scaffold and independent source-identity gate created; no source access.')
