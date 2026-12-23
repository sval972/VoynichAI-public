from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E806_io.py','E806_contract.py','E806_reference.py','E806_geometry.py','E806_render_process.py','audit_E806.py','run_E806_geometry.py','run_E806_geometry_audit.py','run_E806_pre_view.py','run_E806_final.py','prepare_E806_next_view.py','freeze_E806.py','qualify_E806.py','qualify_E806_driver.py','render_E806.py','record_E806_observation.py']
oldpages='[1,2,3,4,5,6,7,8,46,47,48,49]';newpages='[1,2,3,4,5,6,7,8,98,99,100,101,102,103,104,105]'
for name in names:
 t=(R/'tools'/name).read_text(encoding='utf8').replace('E806','E815').replace(oldpages,newpages).replace('[0,1,2,3,4,5,6,7,45,46,47,48]','[0,1,2,3,4,5,6,7,97,98,99,100,101,102,103,104]').replace('[[1,8],[46,49]]','[[1,8],[98,105]]').replace('!=49','!=105').replace('range(49)','range(105)').replace('source_free_49pages','source_free_105pages').replace('eight fixed pages','sixteen fixed pages').replace('ALL_TWELVE','ALL_SIXTEEN').replace('data/raw/external_methods/E805/01_entity.bin','data/raw/external_methods/E814/01_entity.bin')
 if name in ['audit_E806.py','render_E806.py']:t=t.replace('!=12','!=16').replace('==12','==16').replace('<12','<16')
 if name=='freeze_E806.py':t=t.replace("registration_commit='741c216e6'","registration_commit='118b92147'")
 if name=='E806_contract.py':t+='\nfrom tools.E815_identity import identity\n'
 if name=='E806_reference.py':t+='\nfrom tools.E815_identity_reference import identity\n'
 if name=='audit_E806.py':
  a=t.index('def identity(');b=t.index('def final()',a);t=t[:a]+"from tools.E815_identity_reference import identity\n\n"+t[b:]
 if name=='qualify_E806_driver.py':
  needle='assert p.PAGES=='+newpages;t=t.replace(needle,needle+"\ng=q.geometry(fixture);assert g['page_count']==105 and g['fixed_PDF_pages']==p.PAGES and [x['PDF_page'] for x in g['pages']]==p.PAGES and g['pages'][0]['pixels']==[300,420] and g['pages'][-1]['pixels']==[1860,1980];cases.append('fresh105page16schedule-and-generator-truth')")
 with (R/'tools'/name.replace('E806','E815')).open('x',encoding='utf8') as f:f.write(t)
