from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E952_preregistration.json');assert r['before_implementation_sectionconstruction_or_reading']
for source in r['template_paths']:
 assert sha(source)==r['bindings'][source];s=(R/source).read_text().replace('E945','E952').replace('CURRENT_2016_REFERENCE','CURRENT_GRPOLY_REFERENCE')
 name=Path(source).name
 if name=='E945_io.py':
  old=" premise=read('results/E942/v1/independent_audit.json');assert premise['P1']=='FIRST_PAGE_TEXT_LITERAL_COVERAGE_ONLY'and premise['prediction_pass']is True"
  new=" premise=read('results/E951/v1/independent_audit.json');assert premise['P0']=='PASS_SCOPED_PROVENANCE'and premise['prediction_pass']is False and all(v['identity']['features']['prediction_pass']is True and v['outline']['prediction_pass']is False for v in premise['metadata']['extractor_versions'])\n for p,h in read(FREEZE).get('local_source_files',{}).items():assert sha(p)==h"
  assert old in s;s=s.replace(old,new,1)
 if name in ['E945_window_A.py','E945_window_B.py','qualify_E945.py']:
  s=s.replace('PDF_page=1','PDF_page=3').replace("'PDF_page':1","'PDF_page':3").replace("get('PDF_page')==1","get('PDF_page')==3")
  s=s.replace("'II'","'V'").replace("'I'","'IV'").replace("'introduction'","'creationof'").replace("'methodsandparticipants'","'evaluationon'")
  s=s.replace('II. METHODS AND PARTICIPANTS','V. EVALUATION ON').replace('I. INTRODUCTION','IV. CREATION OF').replace('_page1.txt','_page3.txt')
 if name=='E945_driver.py':
  old="old=io.read('results/E943/v1/independent_audit.json');expected={}"
  new="old=io.read('results/E951/v1/independent_audit.json');expected={}"
  assert old in s;s=s.replace(old,new,1)
  old="outline=next(x for x in old['metadata']['extractor_outlines']if x['role']==spec['role'])"
  new="outline=next(dict(role=x['role'],**x['outline'])for x in old['metadata']['extractor_versions']if x['role']==spec['role'])"
  assert old in s;s=s.replace(old,new,1)
 if name=='qualify_E945.py':
  needle="ccase('positive',baseledger);ccase('negative',ledger_for(frames,False),primary=False,secondary=False)"
  extra="""
c=copy.deepcopy(baseledger);c['roles']['A']['claims'][0]['scope']='CURRENT_2016_REFERENCE';ccase('old2016enum_refused',c,primary=None,secondary=None,refused=True)
for field in ['ROLE_TEST','ROLE_DEV']:
 c=copy.deepcopy(baseledger)
 for role in ['A','B']:c['roles'][role]['claims'][1]['field']=field
 ccase('notTRAIN_'+field,c,primary=True,secondary=False)
for field in ['GT_CREATION','GT_UNCERTAINTY']:
 c=copy.deepcopy(baseledger)
 for role in ['A','B']:c['roles'][role]['claims'][0]['field']=field
 ccase('notDEFINITION_'+field,c,primary=False,secondary=True)
"""
  assert needle in s;s=s.replace(needle,needle+'\n'+extra,1)
 s=s.replace('no_page4_or_extra_sourcebody','no_other_page_or_extra_sourcebody').replace('no_page4_results_figure_or_source_followup','no_other_section_body_figure_or_source_followup').replace('no_page4_or_source_expansion','no_other_page_or_source_expansion')
 ast.parse(s);(R/source.replace('E945','E952')).open('xb').write(s.encode())
write('data/metadata/E952_version_lineage.json',dict(utc=now(),template_hashes={p:sha(p)for p in r['template_paths']},old_versions_preserved=True,new_window_page3_IV_V_anchors=True,claim_algorithm_only_current_resource_enum_changed=True,new_E951_identity_subpremise_does_not_upgrade_combined_prediction=False,actual_source_window_not_constructed_or_read=True,local_ignored_PDF_checked_separately_from_Git_staging=True))
print('E952 separate fixed-anchor windows/currentGRPOLY claim modules/owned qualifier built; no actual interval construction or reading.')
