"""Freeze the complete provisional review before any candidate reader result."""
from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.page_corner_controls import check_annotation
O=Path('results/E175/v1');assert not (O/'annotation_freeze.json').exists() and not (O/'outputs.jsonl').exists() and not (O/'features.npz').exists();A=load(O/'annotations.json');M=load(O/'crop_manifest.json');assert len(A)==len(M)==16 and [z['key'] for z in A]==[z['key'] for z in M]
for z,m in zip(A,M):assert z['crop_sha256']==m['crop_sha256']==sha(m['crop_path']);check_annotation(z['annotation'])
r=dict(created_utc=datetime.now(timezone.utc).isoformat(),annotations_path=(O/'annotations.json').as_posix(),annotations_sha256=sha(O/'annotations.json'),crop_manifest_sha256=sha(O/'crop_manifest.json'),cases=16,reviewer='assistant, single provisional image review',blind_to_candidate_model_outputs=True,unblinded_to_source_and_project_context=True,independent_adjudication=False,candidate_outputs_or_logits_computed=False);dump(O/'annotation_freeze.json',r)
paths=[p.as_posix() for p in O.rglob('*') if p.is_file()]+['tools/freeze_E175_corner_annotations.py'];base=['git','-c','safe.directory='+Path.cwd().as_posix()];assert not subprocess.run(base+['diff','--cached','--name-only'],capture_output=True,text=True,check=True).stdout.strip();subprocess.run(base+['add','-f','--',*paths],check=True);subprocess.run(base+['commit','-q','-m','Freeze all provisional natural-corner annotations before reader inference'],check=True);head=subprocess.run(base+['rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip();dump(Path('logs/E175_annotation_freeze_commit.json'),dict(head=head,created_utc=datetime.now(timezone.utc).isoformat(),annotations_sha256=r['annotations_sha256'],no_candidate_outputs_before_commit=True));print(dict(head=head,annotations=16))
