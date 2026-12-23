from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E473_preregistration.json');f=load('data/metadata/E473_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E473_WEAK_LABELS');check_guard('E473_WEAK_LABEL_AUDIT')
s=load('results/E473/v1/summary.json');a=load('results/E473/v1/independent_weak_label_audit.json')
assert s['P2']=='SUPPORTED' and a['status']=='pass'
report='reports/E473_WEAK_ANNOTATION_LABEL_READINESS_REPORT.md'
Path(report).write_text('''# E473 — Proposed labels are available for all 47 source word vectors

All 47 token-vector records contain nonempty literal token strings. All nineteen joint gallowId/tokenIdx matches have exactly equal nonempty strings in the shape and vector records, exceeding the frozen prediction of at least seventeen agreements. Every source ordinal, literal token, source tag and numeric endpoint is preserved in the complete ledger. Eight correctness fixtures and a separate direct-source reconstruction audit passed.

This is source-internal consistency, not independent reading agreement. The source tags distinguish “gallow” and “free” annotation routes; they do not establish separate witnesses or linguistic provenance. The proposed strings use a familiar transliteration-like notation, but this experiment did not verify its convention, align it to an independent witness, establish physical word boundaries or equate string length with glyph count. One-word and one-character-looking annotations remain complete records; none were selected or corrected to suit a reader.

The 47 records belong to the same already exposed TRAIN foldout region. Their labels are newly exposed proposed annotation values, not known ground truth. No image views, recognition inference, dictionary matching, language attribution or protected-text access occurred. The previous image association and numerical source links remain separate evidence.

Outputs were bound before audit. Producer body took 0.19 seconds; guarded execution and audit took 3.04 and 2.99 seconds. No physical storage events. Sources, tokenization, witnesses and models were unchanged; no network, GPU or Azure resources.

Next verify the source's transcription convention and complete image pairing before a weak-label recognition experiment. Defer any claim of decoding or supervised ground truth until independent evidence supports it. In parallel, test whether a constrained compound calendar-label model explains the already exposed peripheral labels.

## Plain-language explanation

**Question.** Does the annotation source provide proposed readings for the word guides?

**Approach.** We checked every one of its 47 records and compared the nineteen readings that occur in two parts of the same source.

**Findings.** All 47 have proposed readings, and the nineteen repeated entries agree exactly.

**Limitations.** The same source can repeat the same mistake. These are provisional readings of unknown writing, not translations or independently confirmed words.

**Next step.** Check how those readings were made and whether they match the image before using them to train or evaluate recognition.

[Protocol](../experiments/E473_WEAK_ANNOTATION_LABEL_READINESS_PROTOCOL.md), [complete ledger](../results/E473/v1/complete_weak_label_ledger.json), [independent audit](../results/E473/v1/independent_weak_label_audit.json).
''',encoding='utf8')
dump(Path('results/E473/retention_validation.json'),dict(status='pass_source_label_availability',
 vectors=47,available=47,agreements=19,independent_witness_or_physical_word_truth=False))
print(dict(sealed=seal('E473',report,
 'E473 all 47 source vectors have proposed labels; all nineteen duplicated source entries agree. Eight fixtures and full direct-source audit pass; convention and physical word truth remain unverified.',
 ['tools/E473_annotation_labels.py','tests/test_E473_annotation_labels.py'],
 'Complete TRAIN weak-source label availability; no independent transcription or decipherment',bindings)))
