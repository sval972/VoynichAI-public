from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E576_preregistration.json','data/metadata/E576_refusal_audit_binding.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings);check_guard('E576_INDEPENDENT_REGISTERED_REFUSAL_AUDIT');a=load('results/E576/v1/independent_refusal_audit.json');assert a['reachable_count']<4
report='reports/E576_CONNECTED_SAMPLE_REFUSAL_REPORT.md';assert not Path(report).exists();Path(report).write_text(f'''# E576 — The fixed connected sample is unavailable

The prospective two-unit selection rule refuses before inference. Its original seed reaches only {a['reachable_count']} distinct eligible word type(s), fewer than the required four. There are {a['eligible_type_count']} eligible types in the already exposed training source, but the registered rule does not permit replacing the seed with another component. No solver input, codebook inference or reading query was produced. P2–P5 remain NOT_EVALUATED.

Eight builder fixtures pass. A separate reconstruction of literal BASE_MARK grouping, eligibility and the earliest-overlap rule verifies the refusal. The preparation worker returned exit1 through the registered no-fallback ValueError; its disk guard has no physical errors. The refusal audit closes cleanly. No E574 cap or result was changed.

Before registration, a development fixture used an eight-character codeword despite the intended maximum seven. The builder correctly refused it. The original fixture source and full stderr are preserved, and only the fixture's final value was corrected before qualification/registration. This did not alter the production selection rule or expose source outcomes.

The planned inference pipeline was explicitly copied from E574 with disclosed experiment-path substitutions; the audit adds connected-selection reconstruction, exact codebook reuse and symmetry summaries. All original sources remain unchanged. These inference stages were not executed after refusal. No new native text, GPU, Azure, publication, contact or reset.

## Plain-language explanation

**Question.** Can the original seed word supply a small sample in which words share characters?

**Approach.** We fixed an earliest-overlap rule before looking for the sample, then checked the available words independently.

**Findings.** Not under the strict two-character rule. The required sample cannot be formed, so there is no new decoding result.

**Limitations.** This says nothing against Sanskrit, other scripts or the broader method. It concerns this exact source and selection rule.

**Next step.** Measure shared structure under broader word-length limits on the same exposed training text, with new prospective rules before another inference run. Do not silently substitute a more convenient sample here.
''',encoding='utf8')
dump(Path('results/E576/retention_validation.json'),dict(status='preserved_verified_selection_refusal',audit=a,no_inference=True))
extras=['tests/test_connected_known_builder.py']+[p.as_posix() for p in Path('logs/E576_development').iterdir() if p.is_file()]
print(seal('E576',report,'E576 prospective two-unit connected sample refused: original seed cannot reach four types. No replacement or inference; broaden structural census prospectively.',extras,'Registered known TRAIN selection refusal, no codebook or reading inference',bindings))
