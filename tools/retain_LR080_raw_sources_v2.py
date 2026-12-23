"""Add raw bodies to local Git retention; leave the already sealed manifest intact."""
from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
freeze=load('data/metadata/LR080_framing_freeze.json');verify_bindings(freeze['bindings']);paths=[h['body'] for r in load('results/LR080/v1/source_fetches_delivery_v2.json')['requests'] for h in r['hops']];assert len(paths)==3
base=['git','-c','safe.directory='+Path.cwd().as_posix()];assert not subprocess.run(base+['diff','--cached','--name-only'],capture_output=True,text=True,check=True).stdout.strip()
receipt=Path('logs/LR080_raw_source_retention_addendum_v2.json');assert not receipt.exists();dump(receipt,dict(utc=datetime.now(timezone.utc).isoformat(),reason='Raw bodies hash-bound and retained locally in original seal, but omitted from tracked_artifact_paths; add explicit Git retention without rewriting seal',raw_body_hashes={p:sha(p) for p in paths},original_seal_unchanged=True))
paths += [receipt.as_posix(),'tools/retain_LR080_raw_sources_v2.py'];subprocess.run(base+['add','-f','--']+paths,check=True);subprocess.run(base+['commit','-q','-m','Retain exact authentic cipher source bodies in local Git alongside sealed hashes'],check=True);print(subprocess.run(base+['rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip())
