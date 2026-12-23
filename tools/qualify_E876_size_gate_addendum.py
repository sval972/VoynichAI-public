from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E876_io as io
from tools.E876_fixtures import make
from tools.run_E876 import pipeline
from tools.E876_verify import check
OUT=io.BASE+'/qualification/input_size_addendum';io.local(OUT).mkdir();data=make(OUT+'/positive');source=OUT+'/positive/inputs.json';io.write(source,dict(inputs=data));assert pipeline(OUT+'/positive/run',source);a=check(OUT+'/positive/run',source);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_literal_different'] and a['prediction_NUL_character_sink']
data=make(OUT+'/negative');data['source_bytes']+=1;source=OUT+'/negative/inputs.json';io.write(source,dict(inputs=data));io.local(OUT+'/negative/run').mkdir();records=[]
for mode,exe in [('producer',io.WORKER),('reference',io.BUNDLED)]:
 receipt=OUT+'/negative/'+mode+'_size_gate.json';command=[exe,'-I','-S','-B','-X','utf8','tools/E876_size_gate_control.py',mode,source,OUT+'/negative/run/'+mode+'.json',receipt];s=io.owned(command,OUT+'/negative/'+mode,30);io.write(OUT+'/negative/'+mode+'_supervisor.json',s);assert s['returncode']==0 and not s['timeout'] and s['child_ended'],s['stderr'];r=io.read(receipt);assert r['size_gate_refused_before_body_read'] and r['source_body_reads']==[] and r['no_device_calls'];records.append(dict(path=receipt,SHA256=io.sha(receipt)))
freeze='data/metadata/E876_code_freeze.json';assert io.read(freeze)['bindings']['tools/E876_worker.py']==io.sha('tools/E876_worker.py')
io.write(io.BASE+'/qualification_input_size_addendum.json',dict(utc=io.now(),status='PASS',source_free=True,original_freeze_path=freeze,original_freeze_SHA256=io.sha(freeze),current_frozen_worker_SHA256=io.sha('tools/E876_worker.py'),positive_current_worker_pair=True,negative_before_body_read_controls=records,all_owned_children_ended=True,no_actual_ftfy_source_or_device_calls=True,original_qualification_and_freeze_unchanged=True));print(json.dumps(dict(status='PASS',positive_pair=1,size_before_read_controls=2,no_original_artifact_rewrite=True)))
