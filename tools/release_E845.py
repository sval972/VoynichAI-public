"""Correct a provenance label before source use; preserve original freeze bytes."""
from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E845_io as io
io.verify();old=io.read('data/metadata/E845_code_freeze.json');assert old['registration_commit']=='9b07420ab'
commit='0bf9595ab';verified={}
for p in ['data/metadata/E845_preregistration.json','experiments/E845_FIXED_RUN_CONTEXT_PROTOCOL.md','tools/register_E845.py','logs/storage_resume_2026_10_03/E845_registration_v1_guard.json']:
 x=subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True);assert x.stdout==io.local(p).read_bytes();verified[p]=io.sha(p)
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/independent_audit.json']:assert not io.local(p).exists()
note='data/metadata/E845_commit_reference_correction.json'
io.write(note,dict(utc=io.now(),original_freeze_path='data/metadata/E845_code_freeze.json',original_freeze_sha256=io.sha('data/metadata/E845_code_freeze.json'),erroneous_unverified_registration_label=old['registration_commit'],actual_registration_commit=commit,git_show_byte_equality_checks=verified,source_context_not_created_or_read=True,original_protocol_qualification_code_and_freeze_unchanged=True,correction_is_metadata_only_not_scientific_gate_repair=True))
paths=['data/metadata/E845_code_freeze.json',note,'tools/release_E845.py']
io.write('data/metadata/E845_release_freeze_v2.json',dict(utc=io.now(),actual_registration_commit=commit,original_freeze_preserved=True,original_frozen_code_bindings=old['bindings'],bindings={p:io.sha(p) for p in paths},no_source_use_before_correction=True))
print('Correct registration commit0bf9595ab verified by four git-show byte checks; original freeze unchanged.')
