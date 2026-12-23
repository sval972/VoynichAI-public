from pathlib import Path
import sys,json,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E892_io as io
from tools.E892_preflight import check
reg=io.read(io.REG);ready=check()
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
assert reg['protocol_path']in reg['bindings'];assert io.identity(io.local(reg['font_source']['path']))=={k:reg['font_source'][k] for k in ['bytes','SHA256']}
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['actual_font_parses_target_imports_or_control_rasters']==0 and len(q['staged_failures'])==5 and q['all_owned_children_ended']
for p,h in q['reused_bindings'].items():assert io.sha(p)==h,p
enum=io.read(io.BASE+'/qualification_enum.json');assert enum['status']=='PASS' and enum['actual_target_imports_or_font_parses']==0
release=io.read(io.BASE+'/qualification_release.json');assert release['status']=='PASS' and release['actual_fontparses_targetimports']==0
tags=['E892_registration_v1','OP_E892_support_v1','OP_E892_prefreeze_label_v1','E892_qualification_v1','E892_enum_qualification_v1','E892_release_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,reg['protocol_path'],'tools/register_E892.py','logs/storage_resume_2026_10_03/E892_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
prior=io.read('data/metadata/E888_code_freeze.json');toolpaths=[p for p in prior['bindings'] if p.startswith(('tools/','src/'))]
for p in toolpaths:assert io.sha(p)==prior['bindings'][p],p
extra=['tools/prepare_frozen_scope_stage_OP_v2.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/stage_completed_scope_OP_v5_stream.py','tools/checkpoint_selected_scopes_target1_v7_stream.py'];paths=list(reg['bindings'])+toolpaths+extra+[io.REG]+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E892*'),('data/metadata','E892*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
for tag in tags:paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E882_code_freeze.json')['runtime_files']
for f in runtime:assert io.identity(Path(f['path']))['SHA256']==f['sha256']
io.write('data/metadata/E892_code_freeze.json',dict(utc=io.now(),completed_freeze_guard_tag='OP_E892_freeze_v1',before_actual_font_parse_or_synthetic_API_pixels=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_case_count=q['case_count'],enum_case_count=enum['case_count'],E890_originals_unchanged=True,sourcefree_staged_failure_count=5,actual_layout=ready,no_actual_control_weight_model_or_native_admission=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime),cases=q['case_count'])))
