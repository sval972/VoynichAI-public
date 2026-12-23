from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E918_io as io
from tools.E844_io import owned,WORKER,decode
from tools.E918_controller import pack
io.permit();spec=io.read('data/metadata/E918_owned_cases.json');assert len(spec['cases'])==12
root=io.BASE+'/run';io.local(root).mkdir(exist_ok=False)
decoder=[]
for name,b in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('badUTF8',b'\xff')]:
 try:decode(b)
 except(ValueError,UnicodeError):decoder.append(name)
 else:raise AssertionError(name)
assert decode(b'{"x":true,"y":null}')==dict(x=True,y=None)
assert pack([('analysis',dict(human_semantics_not_independently_certified=True)),('limitations',dict(human_semantics_not_independently_certified=True))])['analysis']['human_semantics_not_independently_certified']
try:pack([('analysis',None),('analysis',None)])
except ValueError:duplicate_rejected=True
else:raise AssertionError('duplicate output key admitted')
controllers=[]
for case in spec['cases']:
 name=case['name'];out=root+'/'+name
 s=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E918_controller.py',case['source'],out],root+'/'+name+'_controller',20)
 tp=root+'/'+name+'_controller_terminal.json';io.write(tp,s);controllers.append(dict(name=name,terminal=tp,out=out))
 if not s['child_ended']or s['timeout']or s['returncode']!=case['expected']['controller_returncode']:
  break
io.write(io.BASE+'/execution.json',dict(utc=io.now(),controllers=controllers,strict_decoder_refusals=decoder,positive_strict_decode=True,
 duplicate_pair_list_rejected_before_write=duplicate_rejected,namespaced_shared_analysis_metadata_key_accepted=True,
 all_outer_controllers_ended=all(io.read(x['terminal'])['child_ended']for x in controllers),all_cases_attempted=len(controllers)==12))
print('E918 original twelve-case execution retained; independent final not yet performed.')
