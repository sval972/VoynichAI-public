from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E483_preregistration.json');f=load('data/metadata/E483_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E483_PARTIAL_WORD_CONSTRAINTS');check_guard('E483_PARTIAL_WORD_AUDIT')
s=load('results/E483/v1/summary.json');a=load('results/E483/v1/independent_partial_constraint_audit.json')
assert a['status']=='pass'
true=next(v for v in s['models'] if v['actual_truth_key'])
false=next(v for v in s['models'] if v['arm']=='wrong_first_coherent_false')
alternative=next(v for v in s['models'] if not v['actual_truth_key'] and v['arm']=='correct')
assert true['all_word_classes']=={'FEASIBLE_LOCAL_WITNESS':718}
assert false['previously_abstained_non_anchor_classes']['INFEASIBLE_COMPLETE_LOCAL']==41
assert alternative['previously_abstained_non_anchor_classes']['INFEASIBLE_COMPLETE_LOCAL']==23
report='reports/E483_PARTIAL_KEY_UNKNOWN_UNIT_CONSTRAINT_REPORT.md'
Path(report).write_text('''# E483 — Partly unreadable words expose both wrong observed-unit keys

Previously abstained words can constrain a partial key without being fully decoded. Of624non-anchor words containing unfamiliar units,41have no possible local completion under the false-anchor key, and23have none under the residual alternative correct-anchor key. The actual partial key has a valid local completion for every one of all718source words. No search was censored in this batch.

| Fixed partial key | All718words with local witnesses | Complete local impossibilities | Previously abstained non-anchor impossibilities |
|---|---:|---:|---:|
| Actual observed-unit key | 718 | 0 | 0 |
| Residual correct-anchor alternative | 695 | 23 | 23 |
| False-anchor unique key | 676 | 42 | 41 |

The false key's one other impossibility is the already disputed anchor. These new constraints therefore add evidence beyond the78fully covered words that failed to distinguish it in E481. Both non-true candidates are incompatible with at least one independently provided source word under the declared expansion model. This does not retroactively make E480's bounded anchor result unique.

The known words supply literal plaintext. All33observed-unit values remain fixed, including unused values that constrain injectivity. Unknown units receive bounded nonempty substrings only within one word, with repeats tied locally. A returned witness proves local existence; the unknown assignments may differ between words. This is a necessary constraint, not a shared global key recovery, a translation or a language probability.

Eight correctness fixtures passed. An independent recursive solver replayed the iterative searches exactly:2,154word/model cases,15,549visited nodes and2,089directly checked local witnesses. It also verified that the supplied true full-source key is a valid bounded completion. No search cap or candidate values were changed after outcomes.

The source is the same already exposed modern reference TRAIN translation. These are known-answer diagnostics, not new protected validation or manuscript words. Their success depends on reliable word clues and the declared unit-expansion family. Unknown manuscript meaning cannot be supplied by this constraint solver.

Outputs were bound before audit. Producer body0.35seconds; guarded production/audit3.04/3.09seconds, no physical storage events. No new source segmentation, normalization, native/protected values, image views, model training, GPU, network or Azure work.

Next preserve this completed inference diagnostic chain and return to independently grounded physical/source clues. A later dictionary-backed expansion hypothesis needs its own known-source, missing-answer and capped-search qualification before native use.

## Plain-language explanation

**Question.** Can a word help test a key even when some of its written units are unfamiliar?

**Approach.** We kept the known parts fixed and asked whether any consistent choices for the missing parts could produce the known word.

**Findings.** Forty-one previously unreadable words reject the false key;23reject the other ambiguous key. The actual key remains possible for every word.

**Limitations.** We already knew what these reference words said. Finding a possible completion for each word does not prove one complete key works everywhere or supply manuscript meanings.

**Next step.** Seek reliable image/text and historical-source evidence, and qualify any new dictionary-based decoding family separately.

[Protocol](../experiments/E483_PARTIAL_KEY_UNKNOWN_UNIT_CONSTRAINT_PROTOCOL.md), [summary](../results/E483/v1/summary.json), [independent audit](../results/E483/v1/independent_partial_constraint_audit.json).
''',encoding='utf8')
dump(Path('results/E483/retention_validation.json'),dict(status='pass_necessary_local_constraints',
 previously_unseen_false_key_refusals=41,alternative_key_refusals=23,true_key_refusals=0,
 word_model_cases=2154,censored=0,no_global_or_native_key_recovery=True))
print(dict(sealed=seal('E483',report,
 'E483 partly unreadable known words reject false key41times andresidualalternative23times;truekeyfeasibleall718. All2,154cases/15,549nodes/2,089localwitnesses independentlychecked. No global/native key inferred.',
 ['src/statistics/partial_unit_expansion_feasibility.py','tests/test_partial_unit_expansion_feasibility.py'],
 'Necessary local known-word constraints with unknown units, not a shared global or native decoding',bindings)))
