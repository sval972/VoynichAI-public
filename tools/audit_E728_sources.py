"""Recompute pinned tree, git blob hashes and bounded request/source records."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','source_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E728_'+n+'.json')['bindings'])
s=load('results/E728/v1/acquisition_summary.json');assert s['complete'] and s['error'] is None and s['GETs']==12 and len(s['admitted'])==10 and not s['source_execution']
commit=json.loads(Path('data/raw/external_methods/E728/01_body.bin').read_bytes());tree=json.loads(Path('data/raw/external_methods/E728/02_body.bin').read_bytes())
assert commit['sha']==s['commit']=='8da2f90bee3ce1c07505fa432fc3729e3f7e02ea'
assert commit['commit']['tree']['sha']==tree['sha']==s['tree_sha'] and tree['truncated'] is False
entries={r['path']:r for r in tree['tree']};selection=load('data/metadata/E728_file_selection_freeze.json')
assert selection['before_source_file_GETs'] and not selection['optional_license_files'] and not selection['missing']
assert [r['path'] for r in s['admitted']]==load('data/metadata/E728_preregistration.json')['required_paths']
total=0
for n,r in enumerate(s['admitted'],3):
    data=Path(r['retained_path']).read_bytes();total+=len(data);assert data==Path(r['raw_path']).read_bytes()
    assert len(data)==entries[r['path']]['size']==r['size']
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==entries[r['path']]['sha']==r['git_blob_sha1']
    assert hashlib.sha256(data).hexdigest()==r['sha256'];data.decode('utf8')
    rec=load(f'results/E728/v1/{n:02d}_receipt.json')
    assert rec['qualified'] and rec['url']==f"https://raw.githubusercontent.com/ambuda-org/vidyut/{s['commit']}/{r['path']}"
for n in range(1,13):
    r=load(f'results/E728/v1/{n:02d}_receipt.json');assert r['status']==200 and r['get_attempts']==1 and not r['errors'] and r['stream']['complete'] and r['stream']['eof_seen'] and not r['redirects_allowed']
base=Path('literature/raw/E728')/s['commit']
g=(base/'vidyut-sandhi/src/generator.rs').read_text(encoding='utf8');sp=(base/'vidyut-sandhi/src/splitter.rs').read_text(encoding='utf8');sounds=(base/'vidyut-sandhi/src/sounds.rs').read_text(encoding='utf8')
assert 'non-SLP1 encodings' in sounds
assert 'rules.add("s".to_string(), "".to_string(), "H".to_string());' in g
assert "replace(' ', \"\")" in sp and 'if first == "sa" || first == "eza"' in sp
read=dict(utc=datetime.now(timezone.utc).isoformat(),manual_attestation=True,full_files={n:len((base/n).read_text(encoding='utf8').splitlines()) for n in ['Cargo.toml','vidyut-sandhi/Cargo.toml','vidyut-sandhi/README.md','vidyut-sandhi/src/generator.rs','vidyut-sandhi/src/sounds.rs','vidyut-sandhi/src/lib.rs','vidyut-sandhi/src/errors.rs','vidyut-akshara/src/lib.rs']},partial_files={'README.md':[28,252,254,257,265],'vidyut-sandhi/src/splitter.rs':[[1,395]]},splitter_unit_tests_unread=True,no_generated_rules_or_source_execution=True,license_payload='NO_ELIGIBLE_FILE_IN_FIXED_ROOT_LOCATIONS; ROOT_MANIFEST_AND_README_DECLARE_MIT',units='SOURCE_EXPLICITLY_SLP1; IAST_MAPPING_NOT_ADMITTED',incompatibility='Generated s|empty->H is applied at nonfinal boundaries by splitter, outside E727 restricted JOIN grammar',scope_closed=True)
dump(Path('results/E728/v1/static_read_scope.json'),read)
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,GETs=12,source_files=10,source_bytes=total,commit=s['commit'],tree_entries=len(entries),gitblob_and_sha256_recomputed=True,all_client_EOF=True,source_execution=False,corpus_admission=False,audit_scope='Exact source identity/bytes/requests/static anchors and manual-read scope; no Rust execution, rule count, Sanskrit accuracy or legal certification.')
dump(Path('results/E728/v1/independent_audit.json'),out);print(out)
