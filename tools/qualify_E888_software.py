from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E888_io as io
from tools.E883_fixtures import make,runtime_value
from tools.E888_software_reference import verify
OUT=io.BASE+'/qualification/software';io.local(OUT).mkdir(parents=True);inputs=make(OUT+'/owned');run=OUT+'/owned/run';io.local(run).mkdir();p=runtime_value(inputs,'SYNTHETIC_FRESH_PREFIX',run);good=verify(p,inputs['reg'],inputs['inventory']);assert good['valid'];cases=['owned_opaque_software_positive']
for label,mutate in [('metadata',lambda v:v['distribution_metadata'][0].__setitem__('version','WRONG')),('primary_origin',lambda v:v['primary_imports'][0].__setitem__('path',v['primary_imports'][1]['path'])),('loaded_SHA',lambda v:v['loaded_module_files'][0].__setitem__('SHA256','0'*64)),('unknown_module',lambda v:v['loaded_module_files'].append(dict(module='SYNTHETIC',kind='UNKNOWN_EXTERNAL_FILE',path='SYNTHETIC_NOT_READ'))),('denial',lambda v:v['denied_audit_attempts'].append(dict(SYNTHETIC=True))),('cache',lambda v:v.__setitem__('source_cache_pyc_count',1)),('sites',lambda v:v.__setitem__('actual_sys_path',list(reversed(v['actual_sys_path'])))),('incomplete_ledger',lambda v:v.__setitem__('module_ledger_diagnostic','SYNTHETIC'))]:
 v=copy.deepcopy(p);mutate(v);assert not verify(v,inputs['reg'],inputs['inventory'])['valid'],label;cases.append(label+'_refused')
assert not any(n in sys.modules for n in ['torch','open_clip','numpy','PIL','safetensors']);io.write(io.BASE+'/qualification_software.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,no_target_imports_or_actual_weightloads=True,reused_E883_owned_fixture_controller_not_real_API=True));print(json.dumps(dict(status='PASS',cases=len(cases))))
