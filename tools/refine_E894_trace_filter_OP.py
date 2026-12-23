from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E894_io as io
folder=io.BASE+'/pre_freeze_editions';io.local(folder).mkdir(parents=True)
for name in ['E894_producer.py','E894_reference.py']:
 p=R/'tools'/name;io.local(folder+'/'+name+'.before_call_filter.bin').open('xb').write(p.read_bytes());s=p.read_text(encoding='utf8')
 if name=='E894_producer.py':needle=' def hook(frame,event,arg):\n';replacement=needle+"  if event=='call':return hook if frame.f_code.co_name in allowed and Path(frame.f_code.co_filename).resolve()==source else None\n"
 else:needle=' def callback(frame,kind,data):\n';replacement=needle+"  if kind=='call':return callback if frame.f_code.co_name in ('worker','raw_file','state_check')and os.path.normcase(os.path.abspath(frame.f_code.co_filename))==identity else None\n"
 assert s.count(needle)==1;s=s.replace(needle,replacement);ast.parse(s);p.write_bytes(s.encode('utf8'))
s=io.local('tools/qualify_E894.py').read_text(encoding='utf8').replace("qualification/current'","qualification/current_v2'").replace("'/qualification.json'","'/qualification_v2.json'");ast.parse(s);io.local('tools/qualify_E894_v2.py').open('x',encoding='utf8').write(s);io.write('data/metadata/E894_trace_filter_refinement.json',dict(utc=io.now(),before_actual_retained_tracing=True,only_exact_source_functions_receive_local_trace=True,exception_selection_projection_and_original_validator_unchanged=True,prior_passed_qualification_and_source_editions_preserved=True));print('E894 tracing restricted at call entry before actual payloads; prior qualified editions retained')
