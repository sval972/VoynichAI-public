from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
reg=read('data/metadata/E1099_runtime_supplement_preregistration_v2.json');assert all(sha(p)==h for p,h in reg['bindings'].items()) and all(not(R/p).exists() for p in reg['original_source_missing_paths']);ret=read('results/E1099/v1/definition_v1/retention_map.json');old={r['original']:r for r in ret['rows']};changes=[]
def patch(path,edits):
    assert path in old and sha(path)==old[path]['original_SHA256'] and sha(old[path]['snapshot'])==old[path]['original_SHA256'];t=(R/path).read_text()
    for a,b in edits:assert t.count(a)==1,(path,a,t.count(a));t=t.replace(a,b,1)
    ast.parse(t);(R/path).write_text(t,encoding='utf8',newline='\n');changes.append(dict(path=path,old_snapshot=old[path]['snapshot'],old_SHA256=old[path]['original_SHA256'],new_SHA256=sha(path),edits=[dict(old=a,new=b) for a,b in edits]))
patch('tools/E1099_io.py',[("OWNED='data/metadata/E1099_owned_manifest.json'","OWNED='data/metadata/E1099_owned_manifest_v2.json'"),("PROFILE='data/metadata/E1099_stage_profile.json'","PROFILE='data/metadata/E1099_stage_profile_v2.json'")])
patch('tools/qualify_E1099_OP.py',[("root=io.BASE+'/qualification/v2'","root=io.BASE+'/qualification/v3'"),("data/metadata/E1099_qualification.json","data/metadata/E1099_qualification_v2.json")])
patch('tools/show_E1099_binary_window_OP.py',[("root=io.BASE+'/qualification/binary_window'","root=io.BASE+'/qualification/binary_window_v2'")])
patch('tools/qualify_E1099_binary_receipt_OP.py',[("root=io.BASE+'/qualification/binary_window'","root=io.BASE+'/qualification/binary_window_v2'"),("data/metadata/E1099_binary_wrapper_qualification.json","data/metadata/E1099_binary_wrapper_qualification_v2.json")])
patch('tools/E1099_lifecycle.py',[("data/metadata/E1099_qualification.json","data/metadata/E1099_qualification_v2.json"),("OP_E1099_qualification_v1","OP_E1099_qualification_v2"),("data/metadata/E1099_binary_wrapper_qualification.json","data/metadata/E1099_binary_wrapper_qualification_v2.json"),("OP_E1099_binary_wrapper_qualification_v1","OP_E1099_binary_wrapper_qualification_v2")])
patch('tools/close_E1099_OP.py',[("data/metadata/E1099_qualification.json","data/metadata/E1099_qualification_v2.json")])
write('data/metadata/E1099_runtime_code_editions_v2.json',dict(utc=now(),before_v2_definition_qualification_and_source=True,source_calls=0,changes=changes));print('E1099 prospective v2 IO/lifecycle/test/binary editions prepared; every old code version retained/hashmapped.')
