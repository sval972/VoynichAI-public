from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E495_preregistration.json');f=load('data/metadata/E495_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E495/v1/summary.json');a=load('results/E495/v1/independent_regex_finite_audit.json');assert a['status']=='pass';check_guard('E495_RELAXATION_QUALIFICATION');check_guard('E495_RELAXATION_AUDIT')
report='reports/E495_PARTIAL_DICTIONARY_RELAXATION_REPORT.md'
Path(report).write_text('''# E495 — Necessary partial-key dictionary gate passes finite qualification

The new gate asks whether any word in a fixed dictionary could match an encoded word after assigned units consume their exact strings. Unassigned occurrences independently consume nonempty strings within the declared length bound. Repeated unknown-unit consistency and injectivity of their eventual values are deliberately relaxed. A negative rules out that partial key under this dictionary/model; a positive does not supply a consistent full key, reading or meaning.

P1/P2 finite soundness passes: 551 partial-key cases, 471 complete relaxed negatives and 80 relaxed positives. Independent 57,582 full injective-codebook checks and a separate regular-expression implementation agree with the entire relaxed language. All consistent finite completions survive; every negative has no such completion. P3 21 of the ordinary positives have no consistent injective completion; two deliberately constructed false positives also remain positive. These are engineered cases, not a false-positive rate for natural text or Voynich.

Twelve scientific fixtures pass, including repeated unknowns, value collisions, fully bound words, literal Unicode and cache-disabled/eviction equivalence. Derived substring/length/prefix/suffix indexes only narrow candidates by necessary properties. The bounded cache changes performance, not semantics. Literal dictionary words and unit IDs remain untouched. Outputs frozen before independent regex/codebook audit; shared literal-string operations disclosed.

Producer/audit guards2.93/2.96seconds, no physical disk errors. No natural/native/protected text, images, model changes or cloud resources. E494 continues with its original algorithm and bounds; this separate qualification does not revise that running test. Next apply the gate to known actual partial keys and every retained alternative from earlier known-text searches, checking complete source word sets without supplied word-by-word meanings. Only complete negatives may become forward-pruning decisions.

## Plain-language explanation

**Question.** Can we reject a bad partial key before every symbol has a value?

**Approach.** We check whether any dictionary word could still fit, giving the unassigned symbols extra freedom. Small examples let us inspect every real completion independently.

**Findings.** Impossible cases are safely rejected. Some cases that pass are still impossible once stricter shared-key rules are enforced, as expected.

**Limitations.** Passing is only permission to keep searching, not a decoded word. A rejection is conditional on the chosen dictionary and encoding model.

**Next step.** Test the gate on known text and prior false partial keys before integrating it into the main search.
''',encoding='utf8')
dump(Path('results/E495/retention_validation.json'),dict(status='pass_necessary_gate_qualification',cases=551,negative=471,positive=80,independent_codebooks=57582,positive_without_consistent_completion=21,deliberate_false_positives=2,no_natural_native_data=True))
print(dict(sealed=seal('E495',report,'E495 necessarypartial-dictionarygate passes551cases/12fixtures and57,582codebooks;471negatives sound,21ordinaryrelaxedpositivesnotcompletable/twodeliberatefalsepositives retained. No native.', ['src/statistics/partial_dictionary_relaxation.py','tests/test_partial_dictionary_relaxation.py'],'Finite necessary-condition qualification; relaxed positives explicitly do not certify global completions',bindings)))
