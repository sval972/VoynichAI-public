"""Fresh-process code-only smoke check, before any new owned/native worker."""
import argparse,json,os,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
parser=argparse.ArgumentParser();parser.add_argument('--output',default='results/preparation/20261121_profile_hurdle/import_guard.json');parser.add_argument('--include-verifier',action='store_true');args=parser.parse_args()
out=(R/args.output).resolve();assert out.is_relative_to(R)
seen=[]
def guard(event,args):
    if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
    p=Path(os.fsdecode(args[0])).resolve();mode=args[1]
    if p.is_relative_to(R):
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert p==out
            return
        assert p.suffix.lower() in ('.py','.pyc','.pyd','.dll'),'Unexpected repository body read: '+str(p)
        seen.append(str(p.relative_to(R)))
sys.addaudithook(guard)
from tools import productive_profile_study,productive_profile_runner
from src.statistics import productive_profile_state
if args.include_verifier:
    from tools import productive_profile_verify,productive_profile_oracle
with out.open('x') as f:json.dump(dict(status='PASS',registered_modules_imported=5 if args.include_verifier else 3,
    repo_code_reads=sorted(set(seen)),manuscript_or_metadata_body_reads=0,
    limitation='Certifies this fresh process only, not earlier uninstrumented small tests'),f,indent=2)
print('CODE_ONLY_IMPORT_GUARD_PASS; manuscript/metadata body reads0')
