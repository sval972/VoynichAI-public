"""Read-only fresh verification of selected completed continuation checkpoints."""
from pathlib import Path
from datetime import datetime,timezone
import sys,time,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
cfg=load('data/metadata/OP003_scoped_resume_audit.json');verify_bindings(cfg['bindings']);root=Path.cwd().resolve();expected={};references=0
for path in cfg['manifests']:
    m=load(path)
    for group in ['hashes','frozen_input_hash_checks']:
        for p,h in m[group].items():expected.setdefault(p,set()).add(h);references+=1
assert all(len(h)==1 for h in expected.values()),'Conflicting frozen hashes require explicit review'
started=time.monotonic();checked={};total=0
for p,hashes in sorted(expected.items()):
    full=(root/p).resolve();assert full.is_relative_to(root) and full.is_file(),p
    h=hashlib.sha256()
    with full.open('rb') as f:
        while chunk:=f.read(1024*1024):h.update(chunk);total+=len(chunk)
    value=h.hexdigest();assert value in hashes,('Frozen artifact changed',p);checked[p]=value
out=Path('results/OP003/v1');out.mkdir(parents=True,exist_ok=False);dump(out/'fresh_selected_hashes.json',checked);dump(out/'summary.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),selected_checkpoints=len(cfg['manifests']),unique_fresh_file_hashes=len(checked),manifest_and_input_references=references,bytes_hashed=total,seconds=time.monotonic()-started,no_new_scientific_experiment=True,no_whole_historical_archive_claim=True,no_native_text_parsed=True,old_versions_preserved=True));print(load(out/'summary.json'))
