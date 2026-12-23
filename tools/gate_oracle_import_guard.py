import importlib,json,os,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));events=[]
def guard(event,args):
    if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
    path=Path(os.fsdecode(args[0])).resolve()
    if path.is_relative_to(R):
        assert path.suffix.lower() in ('.py','.pyc','.pyd','.dll'),'Noncode during import '+str(path)
        events.append(path.relative_to(R).as_posix())
sys.addaudithook(guard)
for name in ('tools.gate_oracle_core','tools.gate_oracle_study','tools.gate_oracle_runner','tools.gate_oracle_verify'):importlib.import_module(name)
print(json.dumps(dict(status='PASS',modules=4,fresh_process=True,repository_noncode_body_reads=0,repository_code_open_events=len(events))))
