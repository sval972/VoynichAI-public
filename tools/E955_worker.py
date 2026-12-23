from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E955_io as io
from tools.E955_access import Access
role,source,output,mode=sys.argv[1:];assert role in ['producer','reference']and mode in ['synthetic','actual']
if mode=='synthetic':assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,output])
else:assert source==io.BASE+'/audit_config.json'and output==io.BASE+'/run/'+role+'.json';io.permit()
config=io.read(source);r=io.read(io.REG)
allowed=set(r['bindings'])|{io.REG,source,'data/metadata/E955_lineage_ledger.json','data/metadata/E955_owned_cases_plan.json'}
for p in allowed:assert not any(io.local(p).is_relative_to(R/d)for d in ['data/raw','data/processed','data/images','literature/raw'])
if role=='producer':
 from tools.E955_A import evaluate
else:
 from tools.E955_B import evaluate
access=Access(allowed);access.install()
before=io.sha(source)
try:value=evaluate(config);status='COMPLETE';error=None
except (ValueError,TypeError,KeyError,UnicodeError,FileNotFoundError)as e:value=None;status='SOURCE_CONTRACT_REFUSAL';error=type(e).__name__
assert not access.denied and io.sha(source)==before
bindings={source:before,**{p:io.sha(p)for p in r['legacy_scientific_code_files']}}
for key,exact in [('ledger_path','data/metadata/E955_lineage_ledger.json'),('cases_path','data/metadata/E955_owned_cases_plan.json')]:
 p=config.get(key)if type(config)is dict else None
 if type(p)is str and(p==exact or io.local(p).is_relative_to(R/(io.BASE+'/qualification')))and io.local(p).is_file():bindings[p]=io.sha(p)
if value is not None:
 plan=io.read(config['cases_path'])
 for c in plan['cases']:bindings[c['input_path']]=io.sha(c['input_path'])
io.write(output,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),role=role,status=status,error_type=error,analysis=value,bindings=bindings,file_access=access.snapshot(),original_code_unchanged=True))
print('E955 scientific actor ended; only current code and artificial inputs addressed.')
