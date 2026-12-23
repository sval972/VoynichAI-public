from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E861_io as io
out=io.BASE+'/qualification/numeric_runtime';io.local(out).mkdir();identities=[]
for label,exe in [('reference',io.WORKER),('producer',io.BUNDLED)]:
 path=out+'/'+label+'.json';s=io.owned([exe,'-I','-S','-B','-X','utf8','tools/E861_numeric_runtime_identity_worker.py',path],out+'/'+label+'_child',15);io.write(out+'/'+label+'_supervisor.json',s);assert s['child_ended'] and not s['timeout'] and s['returncode']==0;v=io.read(path);assert v['math_erf_zero']==0 and v['no_target_package_import'];identities.append(v)
io.write(out+'/qualification.json',dict(status='PASS',source_free=True,actual_numeric_runtime_identities=identities,no_target_imports=True));print(json.dumps(dict(status='PASS',runtimes=2)))
