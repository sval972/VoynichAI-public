from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E414_preregistration.json');audit=load('data/metadata/E414_audit_freeze_v1.json');verify_bindings(reg['bindings']);verify_bindings(audit['bindings']);a=load('results/E414/v1/independent_validation.json');assert a['status']=='pass'
for tag in ['E414_CANONICAL_UNIT_PRODUCER','E414_CANONICAL_UNIT_INDEPENDENT']:check_guard(tag)
report='reports/E414_CANONICAL_SOURCE_UNIT_LEXICAL_REPORT.md';text='''# E414 — Canonical source-defined units do not jointly fit the six-string lexical probe

C1–C5 PASS as execution/constraint checks; native fit result is zero in all eight runs. Same six previously exposed TRAIN strings, all jointly required, exact two preserved source tables separately and four unchanged E377 vocabularies. Canonical STA identifiers are treated as one unit each through an explicit bijection to private-use codepoints; two-character identifiers are never split into letters. Raw E376 outputs, bijections, encoded queries, local domains, unit keys and literal outputs retained. No source/code convention, witness, split or tokenization change.

All5,733 finite cases/480 keys agree with independent forward injective assignments. Eight scientific fixtures pass. Every native root domain independently reconstructed by pairwise equality constraints; a separate fixed-order forward root join independently establishes the entire eight native answer sets, including zero solutions. Across both table conventions13,256 local candidates checked and244 independent join nodes visited. Thus this zero is not merely an unverified absence from a capped search: all eight searches and independent joins completed. Both tables happen to give the same canonical sequences on these six strings; these two convention runs are not independent manuscript samples.

| Fixed inventory | First-string local candidates | Second-string local candidates | Full six-string keys |
|---|---:|---:|---:|
| Arabic AR_LETTERS | 778 | 23 | 0 |
| English EN_LETTERS | 163 | 9 | 0 |
| Hebrew HE_FINAL | 898 | 41 | 0 |
| Latin LA_EXPANDED | 133 | 11 | 0 |

Many individual spellings can fit local word patterns, but none of their assignments stays consistent and injective across all six strings. This contrasts with E412's many arbitrary-block readings because the model family differs. It does not regrade E412 or show which grouping reflects physical handwriting. E413's alternative unit routes are not included in this canonical experiment and will require a separate family.

The restricted model is one canonical source-defined unit to one literal Unicode codepoint, globally injective, with the same four genre-limited Bible-derived inventories. The result rejects that exact combination for these six strings. It does not reject any historical language, shorthand, phonetic cipher, abbreviation, noninjective transformation, or vocabulary outside these inventories. Structural dictionary fitting would still not prove semantic truth if matches were present; earlier wrongunique omission controls remain relevant. No native key, language, sound or meaning established.

Producer2.32seconds; physical guards approximately4.94seconds/2.91seconds and clean. No new native text/image/protected value, source decoder use, download, GPU or Azure. Auditor was frozen after producer counts were seen, disclosed in its registry. Next separately qualify and probe all table-permitted routes, preserving routes alongside keys and literal outputs rather than assuming a key uniquely determines a parse.

## Plain-language explanation

**Question.** Does the existing transcription table's standard grouping give a consistent word-for-word substitution for our six test strings?

**Approach.** We used the standard groups as single units. Each unit had to represent the same letter everywhere, different units had to represent different letters, and all six words had to appear in one unchanged comparison vocabulary. A separate method checked every possibility.

**Findings.** No. Many strings can match dictionary words on their own, but none of those assignments works across all six together.

**Limitations.** The rules and vocabularies are narrow. The Voynich writing could use other groups, other transformations or words missing from these dictionaries. This result cannot tell us the underlying language.

**Next step.** Test the other groupings explicitly allowed by the preserved tables. Keep their uncertainty visible and require evidence beyond dictionary matches before accepting a reading.
''';Path(report).write_text(text,encoding='utf8');dump(Path('results/E414/retention_validation.json'),dict(status='pass',finite_cases=5733,native_runs=8,all_complete_zero_fits=True,independent_complete_native_join=True,predictions=a['predictions'],no_source_or_protected_change=True,no_language_rejection_or_decipherment_claim=True));bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E414_audit_freeze_v1.json']=sha('data/metadata/E414_audit_freeze_v1.json');note='E414 canonical units:C1–C5PASS/5733finite cases/480keys/8fixtures. Both source conventions/allfour vocabularies fullsix0COMPLETE; independent fixedorder join confirms allsets/13256roots/244nodes. No language rejection/native key or tokenization change/clean guards. Next separately qualify all source-permitted alternative routes.';print(dict(status='sealed',paths=seal('E414',report,note,['tests/test_E414_atomic_unit_lexical.py'],'Canonical source convention atomic-unit substitution and independent full-six root joins',bindings)))
