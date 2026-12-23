from pathlib import Path
v=Path('tools/verify_E251_TRAIN_codebook_failures.py').read_text(encoding='utf-8')
old="    if refs:assert all(r['source_archive_sha256']==sha(refs[0]['source_archive']) for r in refs)"
new="    if refs:\n        archive_hash=sha(refs[0]['source_archive']);assert all(r['source_archive_sha256']==archive_hash for r in refs)"
assert v.count(old)==1;v=v.replace(old,new)
marker="assert not (O/'validation.json').exists();q=subprocess.run"
newmarker="amend=load('data/metadata/E251_verifier_resource_amendment_v2.json')\nfor p,h in amend['hashes'].items():assert sha(p)==h\nassert not (O/'validation.json').exists();q=subprocess.run"
assert v.count(marker)==1;v=v.replace(marker,newmarker)
p=Path('tools/verify_E251_TRAIN_codebook_failures_v2.py');assert not p.exists();p.write_text(v,encoding='utf-8');print(dict(status='verifier_v2_prepared',no_native_diagnostic_outputs=True))
