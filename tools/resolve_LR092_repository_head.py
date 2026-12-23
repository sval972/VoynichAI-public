from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,os,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
cfg=load('data/metadata/LR092_preregistration.json');verify_bindings(cfg['bindings']);argv=['git','ls-remote','--symref',cfg['repository']+'.git','HEAD'];env=dict(os.environ,GIT_TERMINAL_PROMPT='0');out=Path('data/raw/external_methods/LR092');out.mkdir(parents=True,exist_ok=False)
record=dict(utc=datetime.now(timezone.utc).isoformat(),argv=argv,attempt=1,clone_or_checkout=False)
try:
    r=subprocess.run(argv,capture_output=True,timeout=60,env=env);(out/'git_stdout.bin').write_bytes(r.stdout);(out/'git_stderr.bin').write_bytes(r.stderr);record.update(returncode=r.returncode,stdout_path=(out/'git_stdout.bin').as_posix(),stderr_path=(out/'git_stderr.bin').as_posix());text=r.stdout.decode('utf8',errors='strict');matches=re.findall(r'^([0-9a-f]{40})\s+HEAD$',text,re.M);record['commit']=matches[0] if r.returncode==0 and len(matches)==1 else None;record['symbolic_ref']=next((line.split('\t')[0][5:] for line in text.splitlines() if line.startswith('ref: ')),None)
except Exception as e:record.update(error_type=type(e).__name__,error=str(e),commit=None)
dump(out/'git_head_receipt.json',record);print(record)
