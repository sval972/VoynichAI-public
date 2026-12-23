"""Prospective namespace editions only; preserve all E1094 originals unchanged."""
from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
oldcall=read('data/metadata/E1094_input_spec.json')['call'];newcall=read('data/metadata/E1098_input_spec.json')['call'];lineage=[]
names=['E1094_selector_A.py','E1094_selector_B.py','E1094_capture.py','E1094_owned.py','E1094_worker.py','E1094_driver.py','E1094_lifecycle.py','E1094_assessment.py','E1094_assessment_qualification.py','E1094_report_definition.py','qualify_E1094_OP.py','qualify_E1094_binary_receipt_OP.py','show_E1094_binary_window_OP.py','authorize_E1094_call.py','verify_E1094_capture_ready_OP.py','receipt_E1094_capture_OP.py','freeze_E1094.py','issue_E1094_launch.py','run_E1094_final_OP.py','prepare_E1094_reading.py','record_E1094_reading.py','close_E1094_OP.py','stage_E1094_release_OP.py']
for name in names:
    src='tools/'+name;dest=src.replace('E1094','E1098');t=(R/src).read_text();t=t.replace(json.dumps(oldcall,separators=(',',':')),json.dumps(newcall,separators=(',',':'))).replace('E1094','E1098')
    if name in ['E1094_assessment.py','E1094_assessment_qualification.py','E1094_report_definition.py','close_E1094_OP.py']:
        t=t.replace('nlpr.ia.ac.cn','hcii-lab.net').replace('CASIA','SCUT').replace('OLHWDB','COUCH').replace('SCUT online','SCUT-COUCH online').replace('392closed','394closed').replace('391closed','393closed').replace('392 closed scopes','394 closed scopes').replace('391 closed scopes','393 closed scopes').replace('four technicalnonpasses','six technicalnonpasses').replace('four\ncomplete technicalnonpasses','six\ncomplete technicalnonpasses').replace('full production binding and controller-runtime','full production binding and relevant-stage runtime').replace('production_controller_capsule','production_relevant_stage_capsule')
    if name=='E1094_worker.py':
        a="cap=copy.deepcopy(io.read('data/metadata/E1087_code_freeze.json')['context_capsules']['bundled' if fault=='wrong_runtime_context' else 'controller'])";assert a in t;t=t.replace(a,"cap=copy.deepcopy(io.read(io.PROFILE)['profile'])\n                if fault=='wrong_runtime_context':cap['roles'].reverse()")
        t=t.replace("cap['records'][0]","cap['runtime_records'][0]").replace("cap['records'].pop()","cap['runtime_records'].pop()")
        a="gate_pass=True\n";assert a in t;t=t.replace(a,"gate_pass=True\n        gate_before=io.LAST_GATE\n",1)
        a="try:io.after(p);same=True";assert a in t;t=t.replace(a,"try:\n        io.after(p)\n        if gate_pass:io.verify(io.OWNED if owned else io.FREEZE)\n        same=True")
        a='runtime_gate_pass=gate_pass,reader_callback_entries=entries';assert a in t;t=t.replace(a,a+',runtime_gate_before=gate_before if gate_pass else None,runtime_gate_after=io.LAST_GATE if gate_pass else None')
    if name=='E1094_driver.py':
        a="values.append(v)";assert a in t;t=t.replace(a,"values.append(v)\n   if v['runtime_gate_pass']:\n    profile=io.read(io.PROFILE)['profile'];paths=sorted(x['path'] for x in profile['runtime_records']+profile['binding_records']);trace=[dict(path=p,phase=phase,kind='FILE_OPEN') for phase in ['BEFORE','AFTER'] for p in paths]\n    for g in [v['runtime_gate_before'],v['runtime_gate_after']]:assert g['gate_pass'] is True and g['selected_file_trace']==trace and g['forbidden_preopen_refusals']==0",1)
    if name=='E1094_lifecycle.py':
        t=t.replace("pins=dict(io.read('data/metadata/E1087_code_freeze.json')['bindings'])","pins=dict(io.read(io.OWNED)['bindings'])")
        t=t.replace("'data/metadata/E1087_code_freeze.json','tools/E1087_runtime.py','tools/E1087_io.py',","'tools/E1096_runtime.py','tools/E1096_technical_preservation.py',io.PROFILE,")
        t=t.replace("io.read('data/metadata/E1087_code_freeze.json')['runtime_files']","io.read(io.PROFILE)['profile']['runtime_records']")
    if name=='close_E1094_OP.py':
        t=t.replace('SCUT_ONLINE_DOCUMENTATION_LOCATOR_REPORT','SCUT_COUCH_DOCUMENT_LOCATOR_REPORT')
    assert 'E1087_runtime' not in t and 'E1087_code_freeze' not in t,(name,'wrong-stage capsule reference')
    ast.parse(t);(R/dest).open('x',encoding='utf8',newline='\n').write(t);lineage.append(dict(old=src,old_SHA256=sha(src),new=dest,new_SHA256=sha(dest)))
for src,dest in [('data/metadata/E1094_capture_code.js.txt','data/metadata/E1098_capture_code.js.txt'),('tools/E1094_capture_V8_checks.js.txt','tools/E1098_capture_V8_checks.js.txt')]:
    t=(R/src).read_text().replace(json.dumps(oldcall,separators=(',',':')),json.dumps(newcall,separators=(',',':'))).replace('E1094','E1098');assert 'CASIA' not in t and 'nlpr.ia.ac.cn' not in t;(R/dest).open('x',encoding='utf8',newline='\n').write(t);lineage.append(dict(old=src,old_SHA256=sha(src),new=dest,new_SHA256=sha(dest)))
write('data/metadata/E1098_code_lineage.json',dict(utc=now(),prospective_editions_before_owned_tests=True,originals_unchanged=True,no_E1087_capsule_import_or_call=True,paths=lineage))
print('E1098 prospective complete encoder/capture/driver/assessment editions created; no owned/source calls.')
