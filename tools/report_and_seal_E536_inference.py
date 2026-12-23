from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E536_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E536_solver_input_binding_v1.json')['bindings'],**load('data/metadata/E536_output_binding_v1.json')['bindings']};verify_bindings(bindings)
s=load('results/E536/v1/summary.json');a=load('results/E536/v1/independent_superset_audit.json');assert s['P2_extra_words_enlarge_set']=='SUPPORTED' and a['word_key_predicates']==34464
for tag in ['E536_DICTIONARY_VARIANT_FREEZE','E536_KNOWN_UNIT_DICTIONARY_SUPERSETS','E536_INDEPENDENT_SUPERSET_AUDIT']:check_guard(tag)
report='reports/E536_KNOWN_UNIT_DICTIONARY_ROBUSTNESS_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E536 — A larger dictionary adds ambiguity, with full independent enumeration still incomplete

The known-unit solver returns 16 compatible keys when the original 473-word vocabulary is supplemented with all 1,864 additional literal word forms from the already exposed external TRAIN contexts. The registered prediction that at least one added-word prefix enlarges the set is supported: each returned additional key is independently checked as a valid full reading under the supplied family. The producer reports complete enumeration, but its largest set has **not yet been independently re-enumerated**: the old backtracking audit reaches its fixed 180-second limit. That censoring is preserved, not a failed mathematical fit or a reason to silently raise the limit.

| Added external types | Total dictionary types | Producer keys | Unanimous / varying positions |
|---:|---:|---:|---:|
| 0 | 473 | 2 | 715 / 3 |
| 187 | 660 | 2 | 715 / 3 |
| 466 | 939 | 2 | 715 / 3 |
| 932 | 1,405 | 2 | 715 / 3 |
| 1,864 | 2,337 | 16 | 712 / 6 |

Both independently hashed label presentations return identical decoded sets in every complete producer condition. All oracle-retaining conditions include the known actual key and E500 countermodel. Every reported unanimous reading is correct against the audit-only control source; this is not manuscript accuracy or a claim that partial-list agreement is generally trustworthy. Supplying a known feasible actual key in the control changes what can be checked after inference.

## What was actually supplied

The correct BASE_MARK grouping rule, all 718 encoded occurrences and the original complete dictionary remain supplied in the five nested robustness conditions. Extra words are selected by fixed SHA256 order, with no normalization, repaired spelling, scoring or convenient choice. E520's fully admitted contexts contain 1,888 distinct word forms; 24 overlap the original 473 types, leaving 449 original types absent from the external-only vocabulary. This is a small heterogeneous already exposed corpus, not a complete Sanskrit dictionary or independent confirmation of language.

The enlarged vocabulary contains 431 target unit types. The key maps the 219 observed cipher units injectively into that inventory; unused target units are allowed. The closed-set incidence argument from E535 is deliberately not used. Original source/markers/punctuation and all uncertainty remain unchanged. These results do not show recovery with an unknown unitizer, vocabulary, language or missing original forms.

Removing the first actual source word from the full union gives zero keys; the external-only dictionary also gives zero. Independent backtracking completely confirms both zeros. These are finite contradictions for the specific word lists and supplied unit family, not rejection of a language or general writing mechanism. External-only failure is unsurprising given the coverage deficit and is not evidence against Sanskrit.

## Verification scope

Twenty source-free selection/adapter/relabel fixtures pass. The relational solver receives only frozen surrogate queries/dictionaries/caps, with no actual key, original intended text, or raw bridges. All 14 production cases complete within their fixed caps in about 14.54 seconds total. The separate audit reconstructs dictionary selection, Unicode-mark grouping and hash labels; verifies all 34,464 word/key consistency predicates; and replays every reading ledger. Direct finite permutation enumeration agrees with the unchanged relation join in 256 small cases. The independent full-union backtracking search times out; omitted/external-only searches finish with zero. Nested-set squeezing cannot certify intermediate completeness because the largest endpoint differs and was not independently enumerated. All physical storage guards close cleanly.

Thus at least 16 full compatible known-family keys are supported in the largest condition, and the producer's exact 16 count remains qualified by that independent-enumeration gap. No larger prior, score rescue, fresh validation, new native/protected text, image view, GPU/Azure, language ranking or translation occurred. The separate resumable image-source transfer supplies no input.

## Next step

Qualify an independent constraint-propagation implementation against exhaustive finite controls before rechecking the frozen larger problem. Preserve this report and its timeout outcome. Separately, use exact TRAIN image evidence to investigate whether any proposed writing units have a physical basis; the known BASE_MARK generator rule must not be promoted into a manuscript fact.

## Plain-language explanation

**Question.** Did the last test work mainly because we gave it the exact word list?

**Approach.** We kept the known correct words but added more and more words from an existing corpus. We also tried a list missing a required word and the external list alone.

**Findings.** Small additions leave two answers; the largest addition permits at least 16. They agree on 712 words and differ at six positions. The incomplete lists have no fit under this particular rule.

**Limitations.** We still supplied the correct grouping rule and, in the positive tests, all correct words. A second program has checked every returned answer but timed out before proving there are no more in the largest case. None of this reads Voynich.

**Next step.** Improve the independent checker with small fully checkable examples, then verify the saved result without changing the experiment's inputs or original timeout record.
''',encoding='utf8')
dump(Path('results/E536/retention_validation.json'),dict(status='pass_sound_superset_witnesses_independent_full_enumeration_censored',producer_full_union_keys=16,independently_validated_word_key_predicates=34464,additional_external_word_types=1864,external_only_zero_independently_complete=True,omitted_zero_independently_complete=True,independent_full_union_complete=False,not_native_decipherment=True))
print(dict(sealed=seal('E536',report,'E536 external-word supersets expand known-family keys2→atleast16;34464word/key predicates audited. Producer16complete, independent full-union backtracking180sCENSORED preserved; omitted/external-only zeros independently complete. Correct unitizer/oracle words supplied.', ['src/statistics/lexicon_superset_controls.py','tests/test_lexicon_superset_controls.py'], 'Known-family dictionary robustness with explicit oracle coverage and independently censored enumeration',bindings)))
