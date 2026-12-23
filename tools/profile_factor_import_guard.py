"""Fresh code-only imports; no repository data/metadata body reads."""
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
for name in ('src.statistics.conditioned_hurdle_cells','src.statistics.profile_factor_crossover','tools.profile_factor_study','tools.profile_factor_runner','tools.profile_factor_verify'):
    importlib.import_module(name)
print(json.dumps(dict(status='PASS',modules=5,fresh_process=True,repository_noncode_body_reads=0,repository_code_open_events=len(events))))
