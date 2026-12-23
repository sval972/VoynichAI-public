from pathlib import Path
import sys,subprocess,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1092_io as io
from tools.E1010_process_tree_v2 import stop_tree
root=io.BASE+'/qualification';io.owned(root).mkdir(parents=True,exist_ok=False);io.owned(root+'/.gitattributes').open('x',encoding='ascii').write('*.pdf -text -diff\n*.bin -text -diff\n');command=[io.read(io.SPEC)['BUNDLED'],'-B','-X','utf8',str(R/'tools/E1092_owned_factory.py')];timeout=False
with io.owned(root+'/factory_stdout.bin').open('xb')as o,io.owned(root+'/factory_stderr.bin').open('xb')as e:
    p=subprocess.Popen(command,cwd=R,env=io.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:code=p.wait(timeout=20)
    except subprocess.TimeoutExpired:timeout=True;stop_tree(p,io.owned(root+'/factory_cleanup'));code=p.wait(timeout=2)
io.write(root+'/factory_terminal.json',dict(command=command,parent_pid=os.getpid(),child_pid=p.pid,returncode=code,child_ended=p.poll()is not None,timeout=timeout));assert code==0 and not timeout
pins=dict(io.read('data/metadata/E1087_code_freeze.json')['bindings']);pins.update(io.read(io.REG)['bindings']);pins[io.REG]=io.sha(io.REG)
for folder,pattern in [('tools','*E1092*'),('data/metadata','E1092*'),('experiments','E1092*'),(root,'*')]:
    for path in(R/folder).rglob(pattern):
        if path.is_file()and path.suffix not in ['.pyc','.pyo']:pins[path.relative_to(R).as_posix()]=io.sha(path.relative_to(R).as_posix())
io.write(io.OWNED_MANIFEST,dict(utc=io.now(),bindings=pins,actual_context_runtime_gate_mandatory=True,owned_input_root=root,source_text_APIs=0));print('E1092 owned fixtures and explicit prospective production binding manifest ready; no source text.')
