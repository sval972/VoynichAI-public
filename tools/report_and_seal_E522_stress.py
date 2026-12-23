from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E522_preregistration.json');f=load('data/metadata/E522_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E522/v1/summary.json');a=load('results/E522/v1/independent_natural_probability_audit.json');assert a['status']=='pass';check_guard('E522_FROZEN_PRIOR_KNOWN_STRESS');check_guard('E522_NATURAL_PROBABILITY_AUDIT')
scores=load('results/E522/v1/all_scores.json');candidates=[r for r in scores if r['order']==5 and not r['identity'].startswith('ORDER')];shortest=min(r['total_events'] for r in candidates);length_best=[r['identity'] for r in candidates if r['total_events']==shortest];assert length_best==['ORACLE_TRUTH'];controls=load('results/E522/v1/word_order_controls.json');assert all(r['original_strictly_better'] for r in controls if r['order'] in [2,5])
report='reports/E522_EXTERNAL_PRIOR_KNOWN_STRESS_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E522 — Context recognizes ordering but fails the stronger known-key selection test

The frozen small external model trains on 517 segments / 22,955 literal codepoints, with 55 training characters and END/UNK categories. It scores 82 distinct projected candidate readings: 80 wrong dictionary-search keys, the explicitly oracle-supplied actual key, and one oracle-informed wrong alphabet-preserving swap. There are also eleven within-line word-order controls. No key is newly inferred and no Voynich text is decoded.

The preregistered prediction fails: the five-character-context prior does not place the actual key strictly first in both score views. Results for total versus per-event mean natural-log probability:

| Previous-character context | Actual key rank, total | Actual key rank, mean | Actual minus best wrong, total |
|---|---:|---:|---:|
| 0 (unigram) | 1 | 73 | +3.9611 |
| 2 | 1 | 82 | +1.9679 |
| 5 | 7 | 81 | −3.7186 |

The simplest length preference also selects the actual key uniquely: 6,276 predicted events versus 6,277–6,303 for wrong readings. Thus first rank under unigram or order two does not demonstrate added context value. Mean likelihood answers a different question and favors wrong readings here; switching between score views after seeing the answer would be a rescue, not confirmation. The five-character total-score winner is INFERRED_64, a known wrong key. These are one source and heavily related alternatives, not independent successes/failures or a statistical population accuracy estimate.

All eleven word-order controls preserve characters and predicted-event counts. Unigram scores agree within the fixed tolerance. Original word order scores higher than every shuffle/reversal at orders two and five; the five-character advantage ranges from about 165.7 to 288.8 natural-log units. That useful structural signal coexists with failed fine key selection. It does not certify grammar, meaning or answer presence. All candidate readings have two unknown-category occurrences; their literal identities remain preserved.

In both missing-answer subsets, raw argmax still selects only wrong candidates. This is expected because truth is absent by construction. The prior has no calibrated abstention rule, and a score margin does not supply one. The actual key's inclusion in the 82-candidate audit was oracle assistance, not something achieved by the dictionary search or prior.

The independent audit checks all 33,080 model count rows, 93 input identities, 279 aggregate score rows and 14,508 segment scores by separately built event counts and suffix-unwinding arithmetic. Candidate invariants, source spans, ranks and missing-answer controls agree. Nine correctness fixtures pass and both storage guards are clean.

Limitations include a small external corpus, related sources, genre/era mismatch, source uncertainty, unestablished punctuation parity, an old token view lacking colon characters, and a character model without syntax or meaning supervision. No source repair, hyperparameter tuning, protected evaluation or language-family claim was made. The appropriate next step is a fixed failure decomposition and a same-length control, rather than interpreting the top score as a decoding or increasing the model until this answer wins.

## Plain-language explanation

**Question.** Can the model choose the right reading among wrong ones that are all made of dictionary words?

**Approach.** We trained on other Sanskrit texts, compared eighty wrong readings plus the known correct one and a carefully constructed wrong alternative, and included simple length/frequency checks. We also shuffled word order without changing the words.

**Findings.** The model notices normal word order, but the longest-context model puts six wrong readings ahead of the correct reading. Merely preferring the shortest reading does better in this particular test.

**Limitations.** A text can look language-like and still be decoded incorrectly. The training texts and older control also differ in formatting and subject matter. This is a method test, not a manuscript breakthrough.

**Next step.** Identify which local score changes caused the failure, then test equal-length alternatives so that length cannot supply the answer. Keep a route for rejecting a candidate list that lacks the truth.
''',encoding='utf8')
dump(Path('results/E522/retention_validation.json'),dict(status='pass_computation_primary_prediction_failed',P1=s['P1'],source_control_only=True,oracle_supplied_not_inferred=True,length_best=length_best,context_key_selection_not_established=True,parity_unestablished=True))
print(dict(sealed=seal('E522',report,'E522 frozen external prior fails primary known-key selection: actual total ranks 1/1/7 at context 0/2/5; mean ranks 73/82/81. Length alone selects actual; all 11 order controls score worse with context. Missing-answer raw ranking remains wrong, no calibrated abstention.',['src/statistics/segment_character_prior.py'],'Known-source oracle stress test, not inferred key or native decipherment',bindings)))
