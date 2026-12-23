"""Fresh code-only import check; no manuscript/metadata bodies are permitted."""
import importlib,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));opened=[]
def guard(event,args):
    if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
    p=Path(os.fsdecode(args[0])).resolve()
    if p.is_relative_to(ROOT):
        assert p.suffix.lower() in ('.py','.pyc','.pyd','.dll'),'Noncode body during import '+str(p)
        opened.append(p.relative_to(ROOT).as_posix())
sys.addaudithook(guard)
for module in ('tools.profile_cell_study','tools.profile_cell_runner','tools.profile_cell_verify'):
    importlib.import_module(module)
print(json.dumps(dict(status='PASS',fresh_process=True,modules=3,repo_noncode_body_reads=0,repo_code_open_events=len(opened))))
