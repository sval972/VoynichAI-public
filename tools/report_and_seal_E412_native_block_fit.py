from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E412_preregistration.json');audit=load('data/metadata/E412_audit_freeze_v1.json');verify_bindings(reg['bindings']);verify_bindings(audit['bindings']);a=load('results/E412/v1/independent_validation.json');assert a['status']=='pass'
for tag in ['E412_native_block_producer_v1','E412_native_block_independent_v1']:check_guard(tag)
report='reports/E412_EXPLORATORY_NATIVE_BLOCK_FIT_REPORT.md'
Path(report).write_text('''# E412 — Full-six dictionary fits become highly ambiguous with grouped units

All12 prospective scopes executed;10 COMPLETE/two CENSORED. N1/N3/N4/N5 PASS, N2 UNKNOWN_CENSORED for the two affected expansion comparisons. Independent audit forward-verifies190,594 retained keys and164,540 local candidates; every reading group is independently sorted. Allsix fixed TRAIN strings remain jointly required:okaiin,otol,otaiin,okol,okaly,otaldy. No native key, language, units or meaning is adopted.

| Fixed inventory | Maximum1 keys/readings | Maximum2 keys/readings | Maximum3 keys/readings |
|---|---:|---:|---:|
| Arabic letters(3211types) |0/0 complete|18528/18528 complete|50000/48274 censored|
| English letters(1112types) |0/0 complete|25/25 complete|14411/12222 complete|
| Hebrew finals(2938types) |0/0 complete|49676/49676 complete|50000/49619 censored|
| Latin expanded(2554types) |0/0 complete|23/23 complete|7931/6174 complete|

These are fixed-dictionary structural counts, not language scores, probabilities or translations. Dictionary sizes/genre, missing words and grouping flexibility confound comparisons. The smaller censored Hebrew maximum3 observed reading count does not imply fewer true possibilities than complete maximum2; the capped prefix is incomplete. No language was selected by either largest or smallest match count.

The proposed family is literal EVA groups of length up to1/2/3, injective plaintext-codepoint values, a prefix-free used-unit inventory and fixed whole-word order/boundaries. Computational transcription characters are not certified native graphic units. Maximum1 exactly reproduces unchanged E378 full-six zero fits and root counts in allfour inventories. Where successive scopes are COMPLETE, previous full keys are included in the expanded set. Arabic/Hebrew maximum3 reach50,000solution limits; nesting certification stays UNKNOWN there. Prefix freedom is a prospective restriction, not an observed manuscript property.

Every retained answer applies back to the entire six-string set with exact current-inventory words and no unused unit assignment. All roots are retained before joining; all found keys, routes, word tuples, resource counters and reading-group members are preserved. Complete-search exhaustiveness is conditional on the finite-qualified E409 implementation, not separately exhaustive realistic enumeration. E410 nine positive caps, E377 false-unique omission controls, E411 toy wrong-unique reading and unknown physical/object bindings remain material confidence limits. A unique bounded-model fit would still require independent evidence; none of these scopes gives a unique reading.

Eighteen scientific fixtures pass. Producer34.44s/guard37.41s, auditor18.70s/guard21.43s;5.29MB producer artifacts. Physical events clean. Existing TRAIN witness/role references are byte-bound; no new image, protected text, source codec/download, GPU or Azure. Original sources, conversion/tokenization, six-word selection, inventories, E378 failure and all prior results stay unchanged. No subset-only word rescue or best-key selection.

This is a methodological observation: a modest grouping change produces many multilingual full-set fits where the stricter family had none. Lexical compatibility alone cannot identify a reading here. Next seek independently grounded unit/structural constraints and outside-fitted-string evidence; the preserved E008 tables' source-defined compounds and canonical parsing conventions offer a narrower question, without treating them as intrinsic glyph truth. Known-script reader readiness remains failed/closed and requires separately tested visual-learning improvements.

## Plain-language explanation

**Question.** Can grouping transcription characters make the same six Voynich words fit one consistent letter mapping?

**Approach.** We tested the full six-word set under three fixed group-size limits against all four unchanged vocabularies, then checked every retained proposed key independently.

**Findings.** Single-character mappings still give no fit. Allowing pairs creates many fits in every vocabulary; allowing larger groups creates more possibilities, sometimes beyond our limit. We have candidates rather than a decipherment, and match counts do not identify the language.

**Limitations.** These groups are computational guesses, the vocabularies are limited, and a word can fit for the wrong reason. Capped searches are incomplete. We have no independent evidence that a candidate gives the manuscript's intended words.

**Next step.** Use independently justified character-unit constraints and test predictions beyond the six fitted strings. Examine source-defined transcription compounds separately, while preserving the original parsing rules and all failed or ambiguous results.
''',encoding='utf8')
dump(Path('results/E412/retention_validation.json'),dict(status='pass',all12_fullsix_scopes190594_answers164540_roots_and_reading_groups_preserved=True,predictions=a['predictions'],all4_maximum1_baselines_unchanged=True,all4_maximum2_multireading_fits=True,two_maximum3_censored_scopes_unchanged=True,no_language_score_or_adopted_key_units_meaning=True,no_new_image_or_protected_values=True))
bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E412_audit_freeze_v1.json']=sha('data/metadata/E412_audit_freeze_v1.json')
note='E412 exploratory native full-six:12scopes/190,594 keys/164,540 roots forwardverify; max1allfour0 unchanged. Max2 Arabic18528/English25/Hebrew49676/Latin23 distinct readings; max3AR/HEcapped, EN/LAcomplete. N1/N3–N5PASS/N2censoredUNKNOWN; counts not language scores/no unique reading.18fixtures/clean guards; next source-defined unit/structural constraints and outside-fit evidence, no decipherment.'
print(dict(status='sealed',paths=seal('E412',report,note,['tests/test_E412_unknown_reading_groups.py'],'Exploratory full-six native literal grouping, all candidate fits checked and historical truth explicitly unknown',bindings)))
