from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1008_io as io
from tools.E1008_report import render
from tools.E1008_view import render as view
from tools.E1008_metadata_A import project
from tools.E1008_owned_inputs import bind
for p in [io.FREEZE,io.BASE+'/actual_config.json',io.BASE+'/launch_permit.json',io.BASE+'/run',io.BASE+'/independent_audit.json',io.BASE+'/reading']:assert not io.local(p).exists()
root=io.BASE+'/qualification/gates_report';io.local(root).mkdir(parents=True,exist_ok=False);ds,counts=bind(root+'/source');p,_=project(ds['A'],counts);t=view(p);assert len(t)<=4096 and 'sample01'not in t and 'character01'not in t and 'OwnedAlphabet'in t
for value in [p,None]:assert all(x in render(dict(projection=value))for x in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
probes=[]
for name,cmd in [('actual_driver',[sys.executable,'-B','-X','utf8',str(R/'tools/E1008_driver.py')]),('cached_input_gate',[sys.executable,'-B','-X','utf8','-c','from tools.E1008_io import verify_inputs;verify_inputs()'])]:
 with io.local(root+'/'+name+'.stdout').open('xb')as stdout,io.local(root+'/'+name+'.stderr').open('xb')as stderr:
  child=subprocess.Popen(cmd,cwd=R,stdout=stdout,stderr=stderr);code=child.wait(timeout=10)
 assert code!=0;probes.append(dict(name=name,returncode=code,child_ended=True))
 for path in [io.FREEZE,io.BASE+'/actual_config.json',io.BASE+'/launch_permit.json',io.BASE+'/run',io.BASE+'/independent_audit.json',io.BASE+'/reading']:assert not io.local(path).exists()
paths=['tools/E1008_io.py','tools/E1008_driver.py','tools/E1008_report.py','tools/E1008_view.py','tools/qualify_E1008_gates_report_OP.py']
io.write(io.BASE+'/gates_report_qualification.json',dict(utc=io.now(),status='PASS',probes=probes,owned_view_under4096_no_stem_character_or_path=True,five_plain_language_parts=True,actual_source_decodes=0,bindings={p:io.sha(p)for p in paths}));print('E1008 cached missing-freeze gates and bounded explanatory report PASS.')
