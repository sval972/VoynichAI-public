"""Finish unfrozen owned bindings; no source archive bodies opened."""
import argparse,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--root',required=True);args=p.parse_args()
root=(R/args.root).resolve();assert root.is_relative_to(R/'results/preparation/20261121_profile_hurdle/owned')
specpath=root/'owned_spec.json';raw=specpath.read_bytes();spec=json.loads(raw)
assert spec['owned'] is True and not (root/'study/producer_started.json').exists()
with (root/'owned_spec_initial_unfrozen.json').open('xb') as f:f.write(raw)
paths=['experiments/PRODUCTIVE_PROFILE_HURDLE_PROTOCOL_DRAFT.md','tools/profile_hurdle_import_guard.py',
       'tools/qualify_productive_profile_planted.py','tools/seal_profile_hurdle_owned_spec.py']
for name in paths:spec['bindings'][name]=hashlib.sha256((R/name).read_bytes()).hexdigest()
# The complete current source tree was copied by the initial builder. Check every
# entry now without semantic decoding to detect concurrent edits before freeze.
changed=[]
for name,sha in spec['bindings'].items():
    actual=hashlib.sha256((R/name).read_bytes()).hexdigest()
    assert actual==sha,name
specpath.write_text(json.dumps(spec,indent=2,sort_keys=True),encoding='utf8')
with (root/'unfrozen_spec_finalization.json').open('x') as f:
    json.dump(dict(status='READY_FOR_LOCAL_FREEZE',updated_binding_paths=paths,
                   bindings=len(spec['bindings']),source_archive_body_reads=0,
                   native_manuscript_admissions=0,scientific_change='Clarified existing annotation information budget; no model/threshold change'),f,indent=2)
print(json.dumps(dict(status='OWNED_BINDINGS_VERIFIED',bindings=len(spec['bindings']))))
