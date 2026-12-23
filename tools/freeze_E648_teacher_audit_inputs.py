"""Bind opaque audit-only bytes to their prior seal; never parse teacher answers."""
from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
m=load('results/E644/report_artifact_manifest.json');paths=['results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json','results/E644/v1/BLIND/audited_case_answers.json'];b={p:m['hashes'][p] for p in paths};verify_bindings(b)
p=Path('data/metadata/E648_teacher_audit_inputs_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings=b,prior_E644_seal_identity_checked=True,opaque_hashing_only_no_teacher_parsing=True,before_full_control_output_freeze_and_audit=True))
