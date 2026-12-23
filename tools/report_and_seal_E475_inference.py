from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E475_preregistration.json');f=load('data/metadata/E475_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E475_KEY_INFERENCE');check_guard('E475_KEY_INFERENCE_AUDIT')
s=load('results/E475/v1/summary.json');a=load('results/E475/v1/independent_inference_audit.json')
assert a['status']=='pass'
systems=load('results/E475/v1/selected_systems.json')
table='| Control text | Unit view | Complete? | Returned keys | True key returned? |\n|---|---|---|---:|---|\n'
for row in s['case_rows']:
    if row['control']!='correct':continue
    system=systems[row['system_id']]
    table+='| '+system['name']+' | '+system['mode']+' | '+row['status']+' | '+str(row['solutions_found'])+' | '+str(row['truth_key_returned'])+' |\n'
report='reports/E475_KNOWN_TEXT_UNIT_EXPANSION_INFERENCE_REPORT.md'
Path(report).write_text('''# E475 — Exact word clues recover simple keys, but compound keys remain underdetermined

The solver actually inferred keys from opaque unit sequences and twelve exact known-word clues per system. All four CODEPOINT systems had one complete correct key. The Sanskrit BASE_MARK system had 56 complete keys, including the actual key. The other seven compound-unit systems were censored: five reached the 128-key limit and two reached 50,000 nodes without finding any key, although the actual key was valid and in the tested model. The Nepali BASE_MARK partial list included the true key; the other censored lists did not.

'''+table+'''

Across all 36 cases, 25 searches completed and eleven were censored. Correct clues returned the true key in six of twelve systems; only four had a proved unique correct key. Every one-word-rotated crib system completed with no fit. Among missing-true-expansion controls, nine completed with no fit and three were censored; none returned the deliberately excluded true key. No unique wrong key occurred in this particular corpus batch, while the separate correctness fixture demonstrates that wrong exact cribs can have a unique fitting key.

Ten fixtures passed, including twelve exhaustively enumerated toy systems. A separate iterative-stack implementation reproduced all recursive searches: 275,097 nodes and 956 returned keys. Every returned key was directly checked for nonempty length-bounded injective expansions, exact word reconstruction and explicit exclusions. Source selection, observed-unit truth keys and censoring were independently reconstructed. Both implementations share the same source, model and search order; this is computational replication, not independent linguistic evidence.

These controls use bounded first-source-order words from modern reference TRAIN translations, not medieval handwriting or manuscript text. The three unit views select different eligible words under the frozen size rule, so comparisons do not isolate segmentation alone. Exact cribs supply known plaintext; their meanings were not discovered by the solver. No result ranks languages or establishes that Voynich uses these units.

The important negative result is that even correct compound-unit clues can leave many keys or a truncated search. A zero returned-key count from a censored search is not evidence against a language. A complete fit to supplied word guesses is not independent validation of those guesses. Keep key ambiguity, reading ambiguity and unknown-unit coverage separate.

Outputs were bound before audit. Producer body took 0.73 seconds; guarded production/audit took 3.05/3.11 seconds. No physical storage events. No native or protected data, images, model training, GPU, cloud, network or publication.

Next test all inferred keys on subsequent eligible source words that were not supplied as cribs. Abstain where a word contains an unseen unit, retain every possible reading, and distinguish complete-search consensus from agreement among a truncated candidate list. Such TRAIN continuation controls are still not a fresh protected evaluation.

## Plain-language explanation

**Question.** If we already know a few whole words, can we work out what each unknown written unit represents?

**Approach.** We hid the keys of known texts and gave the solver twelve exact word clues. We also tried wrong word pairings and excluded a correct answer on purpose.

**Findings.** Simple character keys were recovered uniquely. Larger joined units often had many possible keys or searches that stopped before finding the known correct answer.

**Limitations.** The word clues were provided, not deciphered. A search that stops early cannot rule out the right answer, and many clues can still leave ambiguity.

**Next step.** Check whether the possible keys agree on additional words that were not used as clues.

[Protocol](../experiments/E475_KNOWN_TEXT_UNIT_EXPANSION_INFERENCE_PROTOCOL.md), [all cases](../results/E475/v1/summary.json), [independent audit](../results/E475/v1/independent_inference_audit.json).
''',encoding='utf8')
dump(Path('results/E475/retention_validation.json'),dict(status='pass_control_execution',
 complete_unique_correct=4,true_key_returned_correct=6,correct_systems=12,
 cases=36,censored=11,native_decipherment_or_language_truth=False))
print(dict(sealed=seal('E475',report,
 'E475 actual unit-expansion inference recovers four simple keys uniquely; compound keys are ambiguous or censored. All 36 cases independently replayed; 956 keys checked. Zero censored returns are not exclusions.',
 ['src/statistics/unit_expansion_crib.py','tests/test_unit_expansion_crib.py'],
 'Known-source key inference, wrong-crib and missing-answer controls; no native language inference',bindings)))
