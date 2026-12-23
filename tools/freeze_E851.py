from pathlib import Path
import sys,subprocess,ast,hashlib,json,xml.etree.ElementTree,xml.dom.minidom,pyexpat
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E851_io as io
reg=io.read('data/metadata/E851_preregistration.json')
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['actual_Poppler_pypdf_XML_fixtures']==3 and len(q['actual_reader_cases'])==5 and len(q['real_owned_process_controls'])==3 and len(q['driver_failure_cases'])==4 and q['actual_source_PDF_XML_parses']==q['real_network_requests']==0
f=io.read(io.BASE+'/qualification/final_branches/qualification.json');assert f['status']=='PASS' and len(f['actual_same_command_required_failure_cases'])==3
tags=['E851_registration_v1','OP_E851_preserve_failure_v1','E851_qualification_v2','E851_final_branches_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
g=io.read('logs/storage_resume_2026_10_03/E851_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason'] and not g['storage_events'];tags.append('E851_qualification_v1')
failure=io.read('data/metadata/E851_source_free_failure_v1.json');assert failure['actual_source_PDF_XML_parses']==0 and not failure['actual_P0_partial']
for k in ['original_code_copies','original_diagnostic_bindings']:
 for p,h in failure[k].items():assert io.sha(p)==h,p
for p in [io.BASE+'/run',io.BASE+'/independent_audit.json',io.BASE+'/reading']:assert not io.local(p).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--','data/metadata/E851_preregistration.json'],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for p in ['data/metadata/E851_preregistration.json','experiments/E851_BOTANICAL_PDF_XML_METADATA_PROTOCOL.md','tools/register_E851.py','logs/storage_resume_2026_10_03/E851_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for folder,pattern in [('tools','*E851*'),('experiments','E851*'),('data/metadata','E851*')] for p in (R/folder).glob(pattern) if p.is_file()]
paths += [p.relative_to(R).as_posix() for p in (R/'results/E851').rglob('*') if p.is_file()]+[p for p in reg['bindings'] if not p.startswith('results/E850/')]
paths += ['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_reference.py','tools/LR154_io.py','tools/E781_reference.py','tools/E781_contract.py','tools/run_with_storage_base_guard_v4.py']
paths += ['logs/storage_resume_2026_10_03/'+t+s for t in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
code="import pypdf,xml.dom.minidom,xml.etree.ElementTree,pyexpat,json;print(json.dumps(dict(version=pypdf.__version__,paths=[pypdf.__file__,xml.dom.minidom.__file__,xml.etree.ElementTree.__file__,pyexpat.__file__])))"
b=subprocess.run([io.BUNDLED,'-X','utf8','-c',code],cwd=R,capture_output=True,check=True);v=json.loads(b.stdout);assert v['version']=='6.10.0'
files=[Path(sys.executable),Path(io.BUNDLED),Path(io.PDFINFO),Path(xml.etree.ElementTree.__file__),Path(xml.dom.minidom.__file__),Path(pyexpat.__file__)]+[Path(p) for p in v['paths']]
# Bind the complete selected pypdf Python implementation, not just its package entry point.
files += list(Path(v['paths'][0]).parent.rglob('*.py'))
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E851_code_freeze.json',dict(utc=io.now(),before_actual_source_PDF_XML_parse=True,registration_commit=commit,four_git_show_byte_checks=True,qualification_version='v2 plus same-command final branches',preserved_source_free_failure_v1=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,pypdf_version=v['version'],selected_fingerprints_not_complete_OS_or_native_dependency_inventory=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count'],registration_commit=commit)))
