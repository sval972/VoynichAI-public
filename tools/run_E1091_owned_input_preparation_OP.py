from pathlib import Path
import sys,subprocess,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1091_io as io
from tools.E1010_process_tree_v2 import stop_tree
manifest='data/metadata/E1091_owned_code_manifest_v1.json';assert io.verify(manifest);folder=io.BASE+'/owned_input_generator';io.local(folder).mkdir(parents=True,exist_ok=False);command=[io.read(io.SPEC)['BUNDLED'],'-B','-X','utf8',str(R/'tools/prepare_E1091_owned_inputs_OP.py')];timed=False;cleanup=None
with io.local(folder+'/stdout.bin').open('xb')as o,io.local(folder+'/stderr.bin').open('xb')as e:
    p=subprocess.Popen(command,cwd=R,env=io.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:code=p.wait(timeout=30)
    except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(p,io.local(folder+'/cleanup'));code=p.wait(timeout=2)
io.write(folder+'/terminal.json',dict(command=command,parent_pid=os.getpid(),child_pid=p.pid,returncode=code,child_ended=p.poll()is not None,timeout=timed,cleanup=cleanup));assert code==0 and not timed and io.read('data/metadata/E1091_owned_inputs_v1.json')['source_document_APIs']==0;print('E1091 actual bundled owned generator ended0; no graph reader/source call.')
