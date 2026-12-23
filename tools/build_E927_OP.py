from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,read,write,sha,now
assert read('data/metadata/E927_preregistration.json')['before_implementation_or_access']
names=['E926_io.py','E926_clock.py','authorize_E926_call.py','issue_E926_launch_permit.py','E926_contract.py','E926_reference.py','E926_window_worker.py','E926_window_driver.py','E926_claim_worker.py','E926_final_driver.py','prepare_E926_reading.py','record_E926_reading.py','qualify_E926.py','freeze_E926.py']
for old in names:
 s=local('tools/'+old).read_text(encoding='utf8').replace('E926','E927')
 if old=='qualify_E926.py':
  s=s.replace("text=TITLE+'\\nBlack labels", "text=TITLE+'\\n## 5 Owned study setup\\nBlack labels").replace('NOT_READY_SOURCE_OR_IDENTITY','NOT_READY_SOURCE_IDENTITY_OR_SECTION')
  s=s.replace("io.write(io.BASE+'/qualification.json',dict(","from tools.E927_named_section_checks import qualify\nextra=qualify(root,call,actor,empty)\nio.write(io.BASE+'/qualification.json',dict(")
  s=s.replace("no_actual_source_native_or_model=True))","no_actual_source_native_or_model=True,**extra))")
 if old=='freeze_E926.py':
  s=s.replace("from tools.E927_claims import TITLE","from tools.E927_claims import TITLE")
  s=s.replace("len(q['fresh_complete_final_entries'])==7","len(q['fresh_complete_final_entries'])==7 and len(q['fresh_named_section_final_entries'])==4 and len(q['named_section_cases'])>=16")
  s=s.replace('OP_E927_selected_preparation_v1','OP_E927_section_preparation_v1')
 ast.parse(s)
 with local('tools/'+old.replace('E926','E927')).open('xb')as f:f.write(s.encode('utf8'))
s=local('data/metadata/E926_capture_code.js.txt').read_text(encoding='utf8').replace('E926','E927');start=s.index('const args=');end=s.index(';',start)+1
s=s[:start]+'const args='+json.dumps(read('data/metadata/E927_tool_plan.json')['calls'][0],separators=(',',':'))+';'+s[end:]
with local('data/metadata/E927_capture_code.js.txt').open('xb')as f:f.write(s.encode('utf8'))
write('data/metadata/E927_version_lineage.json',dict(utc=now(),old_versions_unchanged=True,new_exact_click_and_unique_section5_body_gates=True,no_old_source_rawreturn_tail_or_projection_read=True,old_code_bindings={p:sha(p)for p in ['tools/'+x for x in names]+['data/metadata/E926_capture_code.js.txt','tools/E926_claims.py','tools/E926_claims_reference.py']}))
print('E927 prospective IO/window/final versions created, unchanged oldclaims plus new sectiongates; no click.')
