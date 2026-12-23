from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E806_contract.py','E806_reference.py','E806_geometry.py','E806_render_process.py','E806_io.py','audit_E806.py','run_E806_geometry.py','run_E806_geometry_audit.py','run_E806_pre_view.py','run_E806_final.py','prepare_E806_next_view.py','freeze_E806.py','qualify_E806.py','qualify_E806_driver.py','render_E806.py','record_E806_observation.py']
for old in names:
 s=(R/'tools'/old).read_text().replace('E806','E807')
 s=s.replace('[1,2,3,4,5,6,7,8,46,47,48,49]','[9,10,11,12,13,14,15,16,17,18,19,20]').replace('[0,1,2,3,4,5,6,7,45,46,47,48]','[8,9,10,11,12,13,14,15,16,17,18,19]').replace('[[1,8],[46,49]]','[[9,14],[15,20]]')
 if old=='freeze_E806.py':s=s.replace("registration_commit='741c216e6'","registration_commit='97c24e6ed'")
 if old=='qualify_E806_driver.py':
  s=s.replace("i==8","i==14").replace("last_PDF_page=8","last_PDF_page=14")
  s=s.replace("assert p.PAGES==[9,10,11,12,13,14,15,16,17,18,19,20]","assert p.PAGES==[9,10,11,12,13,14,15,16,17,18,19,20]\ng=q.geometry(fixture);assert g['fixed_PDF_pages']==p.PAGES and [x['PDF_page'] for x in g['pages']]==p.PAGES and g['pages'][0]['pixels']==[420,540] and g['pages'][-1]['pixels']==[705,585];cases.append('fresh-selected-range-and-generator-truth')")
 with (R/'tools'/old.replace('E806','E807')).open('x',encoding='utf8') as f:f.write(s)
