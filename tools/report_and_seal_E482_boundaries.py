from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E482_preregistration.json');f=load('data/metadata/E482_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E482_BOUNDARY_DIAGNOSIS');check_guard('E482_BOUNDARY_AUDIT')
s=load('results/E482/v1/summary.json');a=load('results/E482/v1/independent_boundary_audit.json')
assert a['status']=='pass'
false=next(v for v in s['summaries'] if v['arm']=='wrong_first_coherent_false')
assert false['non_anchor_counts']['DIFFERENCES_NOT_EXERCISED']==77
assert false['non_anchor_counts']['BOUNDARY_SHIFT_MASKED_IN_WORD']==1
report='reports/E482_DIFFERING_UNIT_BOUNDARY_COVERAGE_REPORT.md'
Path(report).write_text('''# E482 — Seventy-seven successful words never test the false key's changed values

Of the78covered non-anchor words that the false key reads correctly,77use none of its differing units. The one remaining word uses the differences but their internal boundary shifts cancel, leaving the same complete literal word. Thus none of those78successes distinguishes the false key from the real one. The624unseen-unit abstentions remain.

The false key changes unit122from “पि” to “ि” and unit139from “म” to “मप”. Where the pair occurs together, “म”+“पि” and “मप”+“ि” yield the same literal string, despite a different division between units. Where the latter unit occurs in the disputed anchor's other context, the inserted material changes the word. These are supplied known-text expansions, not identified manuscript characters or sound values.

The other residual correct-anchor key changes unit119from “प” to “पर” and unit163from “रि” to “ि”. All78covered non-anchor words omit those differing units entirely. Both keys therefore remain compatible with the covered source, as E481reported; successful predictions cannot establish values they never exercise.

This diagnosis separates whole-word agreement from the correctness of its internal unit expansions. A complete key set and many correct words still need tests covering the disputed values in distinguishing contexts. Boundary positions here are cumulative literal codepoint lengths in an engineering encoding, not ink edges or historical glyph counts.

Six fixtures passed. Independent audit reconstructs every expansion value, source role, whole-word concatenation and cumulative boundary:2,154word/model records and282covered boundary reconstructions. Exact bookkeeping does not provide independent word meanings or a blind oracle. All source words are reused known reference TRAIN material; no native hypothesis is refuted.

Outputs were bound before audit. Producer body0.27seconds; guarded production/audit3.03/3.11seconds, no physical storage events. No new inference, protected/native text, image views, models, GPU, network or Azure resources.

Next a separately qualified constraint test may use known partial unit values in previously abstained words without filling the unknown values arbitrarily. Also retain the need for independently justified unit-form and picture/word evidence before any native decoding claim.

## Plain-language explanation

**Question.** Why did the wrong key pass all78other-word checks?

**Approach.** We checked which changed key values each word actually uses and whether changes are hidden when pieces are joined.

**Findings.** Seventy-seven words never use the disputed values. In one word, moving material between neighboring units hides the difference.

**Limitations.** These are known-text controls. Their internal codepoint boundaries are not manuscript letter boundaries, and correct words cannot verify unused key values.

**Next step.** Test disputed values in contexts that distinguish them, using independently supported anchors and explicit unit assumptions.

[Protocol](../experiments/E482_DIFFERING_UNIT_BOUNDARY_COVERAGE_PROTOCOL.md), [complete diagnostic](../results/E482/v1/complete_boundary_diagnostic.json), [independent audit](../results/E482/v1/independent_boundary_audit.json).
''',encoding='utf8')
dump(Path('results/E482/retention_validation.json'),dict(status='pass_known_boundary_diagnostic',
 false_successes_without_disputed_units=77,false_successes_with_cancelled_boundary_shift=1,
 physical_glyph_or_native_truth=False))
print(dict(sealed=seal('E482',report,
 'E482 explains false-key validation:77/78successful non-anchor words omit changed units;one masks a boundary shift. All2,154word/model records audited. Codepoint boundaries are not native glyph truth.',
 ['src/statistics/unit_expansion_boundary_diagnostic.py','tests/test_unit_expansion_boundary_diagnostic.py'],
 'Known literal unit-difference coverage and masked expansion boundaries, no physical glyph inference',bindings)))
