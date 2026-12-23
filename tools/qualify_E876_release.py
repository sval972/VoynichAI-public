from pathlib import Path
import sys,json,copy,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E876_io as io
from tools.E876_reader import text
from tools.LR154_verify import process
OUT=io.BASE+'/qualification/release';io.local(OUT).mkdir(parents=True);cases=[];runtime=[];children=[]
for mode,exe in [('base',io.WORKER),('bundled',io.BUNDLED)]:
 out=OUT+'/'+mode+'.json';command=[exe,'-I','-S','-B','-X','utf8','tools/E876_abi_worker.py',mode,out];begin=io.now();s=io.owned(command,OUT+'/'+mode,30);io.write(OUT+'/'+mode+'_supervisor.json',s);assert s['returncode']==0 and not s['timeout'] and s['child_ended'],s['stderr'];l,z=process(OUT+'/'+mode,command,os.getpid(),30,begin,io.now());r=io.read(out);assert l['utc']<=r['utc']<=s['utc'] and r['pid']==s['child_pid'] and r['parent_pid']==os.getpid() and r['declarations_loaded'] and r['device_query_open_type_write_close_functions_NOT_CALLED'] and r['no_target_imports'];runtime.append(r['wintypes_file']);children.append(dict(path=out,SHA256=io.sha(out)));cases.append('ABI_declarations_only_'+mode)
from tools.E876_verify import check
a=check(io.BASE+'/qualification/good/run',io.BASE+'/qualification/good/inputs.json');s=text(a);assert s.isascii() and len(s)<8000;cases.append('good_derived_summary_bounded')
bad=copy.deepcopy(a);bad['original_records'][0]['value']['version_error']={'message':'X'*9000}
try:text(bad)
except ValueError:cases.append('summary_cap_refused')
else:raise AssertionError('cap')
assert not io.local(io.BASE+'/run').exists() and not (R/'cache/E876').exists()
io.write(io.BASE+'/qualification_release.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,runtime_files=runtime,owned_ABI_children=children,all_owned_children_ended=True,actual_device_functions_NOT_CALLED=True,no_actual_ftfy_source_parse_or_target_imports=True));print(json.dumps(dict(status='PASS',cases=len(cases),ABI_children=2,no_device_calls=True)))
