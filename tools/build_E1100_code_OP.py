"""Prospective E1100 ordinary JSON stage from qualified E1099v2, never old PDFcaps."""
from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
oldcall=read('data/metadata/E1099_input_spec.json')['call'];newcall=read('data/metadata/E1100_input_spec.json')['call'];names=['E1099_io.py','E1099_selector_A.py','E1099_selector_B.py','E1099_capture.py','E1099_owned.py','E1099_worker.py','E1099_driver.py','E1099_lifecycle.py','qualify_E1099_OP.py','qualify_E1099_binary_receipt_OP.py','show_E1099_binary_window_OP.py','authorize_E1099_call.py','verify_E1099_capture_ready_OP.py','receipt_E1099_capture_OP.py','freeze_E1099.py','issue_E1099_launch.py','run_E1099_final_OP.py','prepare_E1099_reading.py','record_E1099_reading.py','stage_E1099_release_OP.py'];rows=[]
for name in names:
    src='tools/'+name;dest=src.replace('E1099','E1100');t=(R/src).read_text().replace(json.dumps(oldcall,separators=(',',':')),json.dumps(newcall,separators=(',',':'))).replace('E1099','E1100')
    t=t.replace('E1100_owned_manifest_v2.json','E1100_owned_manifest_v1.json').replace('E1100_stage_profile_v2.json','E1100_stage_profile_v1.json').replace('E1100_qualification_v2','E1100_qualification_v1').replace('E1100_binary_wrapper_qualification_v2','E1100_binary_wrapper_qualification_v1').replace('/qualification/v3','/qualification/v1').replace('/qualification/binary_window_v2','/qualification/binary_window_v1').replace('E1100_query_definition.json','E1100_open_definition.json')
    assert 'E1087_runtime' not in t and 'E1087_code_freeze' not in t
    ast.parse(t);(R/dest).open('x',encoding='utf8',newline='\n').write(t);rows.append(dict(old=src,old_SHA256=sha(src),new=dest,new_SHA256=sha(dest)))
for src,dest in [('data/metadata/E1099_capture_code.js.txt','data/metadata/E1100_capture_code.js.txt'),('tools/E1099_capture_V8_checks.js.txt','tools/E1100_capture_V8_checks.js.txt')]:
    t=(R/src).read_text().replace(json.dumps(oldcall,separators=(',',':')),json.dumps(newcall,separators=(',',':'))).replace('E1099','E1100');assert json.dumps(newcall,separators=(',',':')) in t;(R/dest).open('x',encoding='utf8',newline='\n').write(t);rows.append(dict(old=src,old_SHA256=sha(src),new=dest,new_SHA256=sha(dest)))
write('data/metadata/E1100_code_lineage.json',dict(utc=now(),prospective_editions_before_owned_tests=True,originals_unchanged=True,qualified_basis='E1099_v2',rows=rows));print('E1100 complete prospective relevantstage/capture editions created; no owned/source call.')
