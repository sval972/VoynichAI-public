"""Adapt only declared source-free fixture schedules; assert every replacement."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/qualify_E839_driver_v4.py').read_text().replace('E839','E841').replace('E841_qualification_v4','E841_qualification_v1').replace('_v3','').replace('_v4','')
replacements=[
 ('for i in range(105):','for i in range(37):'),('source_free_105pages.pdf','source_free_37pages.pdf'),('assert p.PAGES==[1,2,3,4,5,6,7,8]','assert p.PAGES==[25,26,27,28,29,30]'),("g['page_count']==105","g['page_count']==37"),("g['pages'][0]['pixels']==[200,280]","g['pages'][0]['pixels']==[440,520]"),("g['pages'][-1]['pixels']==[350,270]","g['pages'][-1]['pixels']==[570,490]"),('fresh105page8schedule','fresh37page6schedule'),(']*8',']*6'),('for i in [1,2,9]','for i in [25,26,31]'),("['PDF_page']=9","['PDF_page']=31"),("['PDF_page']=2","['PDF_page']=26"),('PDF_page=1,literal_index','PDF_page=25,literal_index'),('if i==1 else []','if i==25 else []'),("and i==1 else 'COMPLETE'","and i==25 else 'COMPLETE'"),('and i==1:','and i==25:'),('last_PDF_page=1','last_PDF_page=25'),('observations/77_view_intent.json','observations/25_view_intent.json'),("['valid','missing'","['valid','displayed_equation','missing'"),("if mode=='missing':dd", "if mode=='displayed_equation':dd['instruction_fields']['REFERENCE_DISTRIBUTION']['basis']='DISPLAYED_EQUATION'\n elif mode=='missing':dd"),("if mode in ['valid','cross_leaf']:","if mode in ['valid','displayed_equation','cross_leaf']:"),('decide(stage_obs,fields,mode==\'partial_view\')','decide(stage_obs,fields,mode==\'partial_view\',reg[\'prior_identity\'])')]
for old,new in replacements:
 assert old in s,old;s=s.replace(old,new)
old="for name in ['E841_geometry.py','E841_contract.py','E841_identity.py']:"
new="for name in ['E841_geometry.py','E841_contract.py','E841_identity.py','E839_contract_v3.py','E839_identity_v3.py','E839_reference_v3.py','E839_identity_reference_v3.py']:"
assert old in s;s=s.replace(old,new)
old="reg=dict(source_path=source,source_sha256=io.sha(source),fixed_PDF_pages=p.PAGES,DPI=144,bindings={});"
new="io.write('synthetic_prior_identity.json',dict(P0='PASS_SCOPED_PROVENANCE',source_sha256=io.sha(source),printed_identity=dict(status='PRINTED_TITLE_AUTHOR_AGREEMENT_ONLY'),SYNTHETIC=True));prior=dict(audit_path='synthetic_prior_identity.json',audit_sha256=io.sha('synthetic_prior_identity.json'),source_sha256=io.sha(source),status='PRINTED_TITLE_AUTHOR_AGREEMENT_ONLY',scope='SYNTHETIC_NOT_HISTORICAL');reg=dict(source_path=source,source_sha256=io.sha(source),fixed_PDF_pages=p.PAGES,DPI=144,prior_identity=prior,bindings={});"
assert old in s;s=s.replace(old,new)
(R/'tools/qualify_E841_driver.py').open('x',encoding='utf8').write(s)
print('E841 source-free schedule/identity/equation qualification driver created; no source parse.')
