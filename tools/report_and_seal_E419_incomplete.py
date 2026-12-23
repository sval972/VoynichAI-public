from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
p=load('data/metadata/E419_preregistration.json');verify_bindings(p['bindings']);a=load('results/E419/v1/incomplete_independent_audit.json');assert a['status']=='pass';check_guard('E419_INCOMPLETE_AUDIT')
report='reports/E419_EXACT_ACQUISITION_INCOMPLETE_REPORT.md'
Path(report).write_text('''# E419 — Exact acquisition incomplete: HTTPS handshake timeout

One registered request attempted the exact LR048-selected model URL. The HTTPS handshake timed out after20seconds; zero source bytes were received. The wheel request was never started. No retry, source substitution, file finalization, installation or inference occurred. This is an acquisition failure, not evidence against a model, language or manuscript hypothesis.

A1/A2 NOT_EVALUATED; A3/A4 PASS. Independent audit verifies all frozen input bindings, the request/failure receipts, absence of both final/partial assets and clean physical-disk events. Worker return1 is the network exception; guard23.48seconds/worker20.22seconds. The exact original producer and planned successful-path auditor remain unchanged. No scientific result was rescued or regraded. Native/protected values and all existing environments remain untouched.

Next: a separately frozen network recovery with the same exact sources/digests and explicit timeout/retry limits. Avoid indefinite fetching or claiming model readiness from metadata. No GPU/Azure resource required.

## Plain-language explanation

**Question.** Can we safely obtain an established reader to diagnose our blank-output problem?

**Approach.** Download exact files and check their published fingerprints before running anything.

**Findings.** The connection timed out before delivering data. Nothing was downloaded or installed.

**Limitations.** This tells us nothing about whether the reader works. It also tells us nothing about Voynich's language or meaning.

**Next step.** Try a bounded, documented connection recovery while keeping this failed attempt intact.
''',encoding='utf8')
dump(Path('results/E419/retention_validation.json'),dict(status='pass',acquisition_status='INCOMPLETE',predictions=a['predictions'],physical_disk_faults=False,raw_source_bytes=0,no_execution_or_corpus_exposure=True))
note='E419 exact-byte acquisition INCOMPLETE:one HTTPS handshake timeout/zero bytes/wheel not attempted. Original protocol/code/failure retained; independent audit frozenbindings and absence exact, physical guard clean. A1/A2not evaluated/A3/A4PASS; next separately bounded same-source network recovery, no model or language negative inference.'
print(dict(sealed=seal('E419',report,note,['tests/test_E419_exact_assets.py'],'Exact acquisition failure preservation; no binary source or functionality certification',p['bindings'])))
