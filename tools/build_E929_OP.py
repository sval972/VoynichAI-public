from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,read,write,sha,now
from tools.E926_claims import TITLE as OLD_TITLE
r=read('data/metadata/E929_preregistration.json');assert r['before_implementation_or_access'];title=r['identity_literal'];dates=r['date_roles']
names=['E926_io.py','E926_clock.py','authorize_E926_call.py','issue_E926_launch_permit.py','E926_contract.py','E926_reference.py','E926_window_worker.py','E926_window_driver.py','E926_claims.py','E926_claims_reference.py','E926_claim_worker.py','E926_final_driver.py','prepare_E926_reading.py','record_E926_reading.py','qualify_E926.py','freeze_E926.py']
for old in names:
 s=local('tools/'+old).read_text(encoding='utf8').replace('E926','E929')
 if old in ['E926_claims.py','E926_claims_reference.py']:
  s=s.replace(repr(OLD_TITLE),repr(title)).replace(repr(OLD_TITLE.casefold()),repr(title.casefold()))
  marker="'VERSION','OUTPUT_DEFINITION'";assert s.count(marker)==1;s=s.replace(marker,"'VERSION',"+','.join(repr(x)for x in dates)+",'OUTPUT_DEFINITION'")
  var='record'if old.endswith('_reference.py')else'c';tail='study_TRAIN_not_provider_admission=True)';assert s.count(tail)==1
  s=s.replace(tail,'study_TRAIN_not_provider_admission=True,date_role_claim_indices={k:[i for i,row in enumerate('+var+"['claims'])if row['field']==k]for k in "+repr(tuple(dates))+'})')
 if old=='qualify_E926.py':
  s=s.replace("literal='Efficient',end=9","literal='DIBCO',end=5")
  s=s.replace("io.write(io.BASE+'/qualification.json',dict(","from tools.E929_date_role_checks import qualify\nextra=qualify(root,call,actor,empty)\nio.write(io.BASE+'/qualification.json',dict(")
  s=s.replace("no_actual_source_native_or_model=True))","no_actual_source_native_or_model=True,**extra))")
 if old=='freeze_E926.py':
  s=s.replace('OP_E929_selected_preparation_v1','OP_E929_record_preparation_v1')
  s=s.replace("len(q['fresh_complete_final_entries'])==7","len(q['fresh_complete_final_entries'])==7 and len(q['fresh_date_role_final_entries'])==2 and len(q['date_role_cases'])>=5")
  s=s.replace('selected_citing_work_not_original_target=True','original_benchmark_DOI_route_not_authenticated_edition=True')
 if old=='E926_final_driver.py':s=s.replace('selected_citing_work_not_original_DIBCO_target=True','original_benchmark_record_not_authenticated_paper_edition=True')
 if old=='authorize_E926_call.py':
  s=s[:s.rindex('print(')]+"print('E929 exclusive intent retained: exactly one frozen DOI-record managed open may execute.')\n"
 if old=='issue_E926_launch_permit.py':
  s=s[:s.rindex('print(')]+"print('E929 committed qualified release admitted before one exact DOI-record managed open.')\n"
 ast.parse(s)
 with local('tools/'+old.replace('E926','E929')).open('xb')as f:f.write(s.encode('utf8'))
s=local('data/metadata/E926_capture_code.js.txt').read_text(encoding='utf8').replace('E926','E929');start=s.index('const args=');end=s.index(';',start)+1
s=s[:start]+'const args='+json.dumps(read('data/metadata/E929_tool_plan.json')['calls'][0],separators=(',',':'))+';'+s[end:]
with local('data/metadata/E929_capture_code.js.txt').open('xb')as f:f.write(s.encode('utf8'))
write('data/metadata/E929_version_lineage.json',dict(utc=now(),old_versions_unchanged=True,new_original_title_and_explicit_date_fields=True,new_exact_DOI_record_open=True,copied_lifecycle_and_identity_labels_corrected_prospectively=True,no_old_source_window_or_tail_read=True,old_code_bindings={p:sha(p)for p in ['tools/'+x for x in names]+['data/metadata/E926_capture_code.js.txt']}))
print('E929 originaltitle/date-role/scopedclaim/full-output versions created, oldsource-code preserved/no open.')
