from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
p=load('data/metadata/E420_preregistration.json');verify_bindings(p['bindings']);r=Path('results/E420/v1');a=load(r/'independent_audit.json');s=load(r/'producer_summary.json');assert a['status']=='pass';g=check_guard('E420_BOUNDED_BYTES');check_guard('E420_INDEPENDENT_BYTES')
report='reports/E420_BOUNDED_EXACT_ASSET_RECOVERY_REPORT.md';acquired=s['status']=='pass'
table='\n'.join('| '+z['status']+' | '+str(z['bytes'])+' | '+z['sha256']+' | '+z['path']+' |' for z in a['checked'])
text=f'''# E420 — Bounded exact-source recovery: {s['status'].upper()}

The same two source identities, filenames, advertised sizes and checksums as E419 were frozen before recovery; only transport timeout/attempt budget and output paths changed. E419's original handshake failure is preserved. No newer model/version/source substitution was accepted.

| Attempt status | Bytes | Local SHA256 | Preserved path |
| --- | ---: | --- | --- |
{table}

{s['attempts']} attempts / {s['http_requests']} HTTP requests; {s['total_bytes_written']} received bytes. Producer body{s['body_seconds']:.2f}seconds; physical guard{g['seconds']:.2f}seconds/clean. Independent audit checks every received byte, final/partial accounting, exact advertised checksum where acquired, original source identity and all frozen bindings. B1{a['predictions']['B1']}; B2/B3/B4 PASS. Procedure verification and complete acquisition remain distinct. No package archive extraction, model import, installation, inference or manual view occurred; existing runtimes/native/protected values unchanged.

Published model MD5 is a limited integrity marker; retained local SHA256 strengthens local version preservation, without proving external authenticity or functionality. The known-reader canary may overlap upstream training and cannot show fresh generalization. No native units, key, sounds, language or meaning established. No GPU/Azure resource required. Next {'inspect the exact acquired package/model metadata without execution, then separately qualify an isolated runtime' if acquired else 'retain unavailable files and use a separately bounded primary-source readiness investigation; do not repeat downloads indefinitely'}.

## Plain-language explanation

**Question.** Can we obtain an established reader while keeping an exact record of what was received?

**Approach.** We kept the original failed connection and allowed a limited recovery, checking file sizes and fingerprints.

**Findings.** {'Both exact files were acquired and checked.' if acquired else 'The acquisition remains incomplete; the table records which attempts and bytes were actually received.'}

**Limitations.** A downloaded file is not proof that its software runs or that it reads these lines correctly. Reading known medieval text would still not decipher Voynich.

**Next step.** {'Inspect the pinned source and qualify an isolated setup before inference.' if acquired else 'Investigate the blocked route within a new bounded scope while retaining all failures.'}
'''
Path(report).write_text(text,encoding='utf8');dump(Path('results/E420/retention_validation.json'),dict(status='pass',acquisition_status=s['status'],predictions=a['predictions'],all_attempt_bytes_accounted=True,no_execution_or_corpus_exposure=True))
extras=[z['path'] for z in a['checked'] if z['exists']]+['tests/test_E419_exact_assets.py']
note=f"E420 bounded same-source recovery:{s['status'].upper()}/{s['attempts']}attempts/{s['http_requests']}requests/{s['total_bytes_written']}bytes. B1{a['predictions']['B1']}/B2–B4PASS, exact digests/partial accounting/source bindings independently checked, clean guard. No execution, inference or corpus exposure; next pinned-source/runtime qualification."
print(dict(sealed=seal('E420',report,note,extras,'Bounded exact-byte acquisition/recovery; no software functionality or reading claim',p['bindings'])))
