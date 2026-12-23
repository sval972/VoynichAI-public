from pathlib import Path
from datetime import datetime,timezone
import hashlib,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','source_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E729_'+n+'.json')['bindings'])
reg=load('data/metadata/E729_preregistration.json');summary=load('results/E729/v1/acquisition_summary.json')
assert summary['all_complete'] and summary['GETs']==3 and not summary['static_review_or_execution'] and summary['source_bytes']==140567
for n,e in enumerate(reg['selected'],1):
    r=load(f'results/E729/v1/{n:02d}_receipt.json');b=Path(r['retained_path']).read_bytes()
    assert b==Path(r['raw_path']).read_bytes() and len(b)==e['size']==r['bytes']
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==e['sha']==r['git_blob_sha1']
    assert hashlib.sha256(b).hexdigest()==r['sha256'] and r['GETs']==1 and r['status']==200 and r['qualified'] and r['stream']['complete'] and not r['error'] and not r['redirects']
    assert r['url']==f"https://raw.githubusercontent.com/ambuda-org/vidyut/{reg['commit']}/{e['path']}"
base=Path('literature/raw/E729')/reg['commit'];auto=(base/'vidyut-lipi/src/autogen_schemes.rs').read_text(encoding='utf8').splitlines();scheme=(base/'vidyut-lipi/src/scheme.rs').read_text(encoding='utf8').splitlines()
assert 'pub const IAST:' in auto[4832] and auto[4958]=='];' and 'pub const SLP1:' in auto[5257] and auto[5359]=='];'
assert '(OM, "oṃ")' in auto[4931] and '(OM, "AUM")' in auto[5335]
assert 'Iast | Iso15919 => u::LATIN_NFD' in scheme[610]
lic=(base/'bindings-python/LICENSE.md').read_text(encoding='utf8');assert lic.startswith('MIT License') and 'Copyright (c) 2022 ambuda.org' in lic
read=dict(utc=datetime.now(timezone.utc).isoformat(),manual_attestation=True,source_role='METHODS_DOCUMENTARY_DISCOVERY_ONLY',read_ranges={'vidyut-lipi/src/autogen_schemes.rs':[[1,155],[4833,4959],[5258,5360]],'vidyut-lipi/src/scheme.rs':[[280,325],[525,615],[860,884]],'bindings-python/LICENSE.md':'COMPLETE'},incidental_scope='Declaration range includes first11AHOMtableentries; these are incidental source text, not a reviewed language hypothesis or corpus.',other_tables_or_complete_runtime_reviewed=False,unicode_norm_source_admitted=False,converter_or_rule_generator_executed=False,corpus_or_native_used=False,license_scope='Binding directory payload; rootMITdeclarations separate; upstreamcommon_maps not acquired',scope_closed=True)
dump(Path('results/E729/v1/static_read_scope.json'),read)
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,GETs=3,files=3,bytes=140567,gitblob_sha256_and_source_anchors_verified=True,exact_commit=reg['commit'],table_and_normalization_policy_kept_distinct=True,no_conversion_or_corpus_or_execution=True,limits='Mechanical provenance/anchor/cap audit; no full transliterator behavior, upstream license review or linguistic proof.')
dump(Path('results/E729/v1/independent_audit.json'),out);print(out)
