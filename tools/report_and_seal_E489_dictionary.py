from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E489_preregistration.json');f=load('data/metadata/E489_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
s=load('results/E489/v1/summary.json');a=load('results/E489/v1/independent_exhaustive_audit.json');assert a['status']=='pass'
check_guard('E489_DICTIONARY_QUALIFICATION');check_guard('E489_DICTIONARY_AUDIT')
cases=load('results/E489/v1/cases.json');known=next(c for c in cases if c['arm']=='known_compound_unique');wrong=next(c for c in cases if c['arm']=='wrong_vocabulary');empty=next(c for c in cases if c['arm']=='empty_vocabulary')
assert known['result']['model_unique_key'] and wrong['result']['model_unique_key'] and empty['result']['status']=='COMPLETE' and empty['result']['solutions_found']==0
report='reports/E489_JOINT_DICTIONARY_EXPANSION_QUALIFICATION_REPORT.md'
Path(report).write_text('''# E489 — Joint dictionary/string-expansion inference passes finite qualification

The new solver infers an injective unit-to-nonempty-string key from a shared dictionary, without supplied word-by-word plaintext. It first enumerates local word/key relations, then joins them under one consistent global key. This is a different model from the earlier one-unit/one-codepoint fit and from E475supplied word cribs. It does not model arbitrary reordering, contextual sound changes, homophones or all writing systems.

P1all six complete finite binary-alphabet cases agree with independent exhaustive full-codebook enumeration; all complete local relations agree too. Thirteen cases: nine complete/four censored,22returnedkeys. Independent480full and582localcodebookchecks pass; eleven scientific fixtures pass. P2all four cap controls remain CENSORED/no certified uniqueness, including localnode, jointcheck, row and totalnode caps. Searching only an incomplete relation cannot prove absence.

The correct compound toy dictionary gives one key0→ab,1→a; a deliberately wrong dictionary also gives a unique different key0→ba,1→b. An empty dictionary gives complete zero. This is expected: model uniqueness depends on the assumed vocabulary, not historical truth. The result is a source-free algorithm qualification, not a decipherment, language test, false-positive rate or evidence for an actual Voynich key.

Outputs frozen before independent audit. E475cribsolver reused by production; auditor separately enumerates all injective keys over six finite strings and decodes literal words directly. Shared Pythonstring/equality operations; independent algorithmic enumeration. Guardedproducer2.91seconds/audit3.00seconds, no physicalstorageevents. No natural/native/protected text, images, cloud/modeltraining or witness changes. Next known-natural encodedTRAINcontrols using fixed full source vocabularies, with missing-answer and wrong-vocabulary arms, coverage and censoring recorded before any native use.

## Plain-language explanation

**Question.** Can we search for a consistent key when one written unit may stand for several letters and we do not know each word's meaning?

**Approach.** We built a search that requires every test word to belong to one fixed dictionary under the same key. Small test cases let us check every possible answer independently.

**Findings.** The search returns the correct complete answer sets and labels unfinished searches as unfinished. It can recover a small compound key, but a wrong dictionary can also produce a unique answer.

**Limitations.** These are artificial examples. A neat dictionary fit alone would not identify Voynich's language or translation.

**Next step.** Test the method on known encoded natural text and inspect missing-answer, ambiguity and prediction behavior before applying it to the manuscript.
''',encoding='utf8')
dump(Path('results/E489/retention_validation.json'),dict(status='pass_source_free_qualification',complete=9,censored=4,independent_full_codebooks=480,independent_local_codebooks=582,wrong_vocabulary_unique_key=True,no_native_or_natural_source=True))
print(dict(sealed=seal('E489',report,'E489 jointdictionary unit-string solver passes13sourcefreecases/11fixtures and480full/582localkeychecks;wrongdictionaryalsoonekey, capsuncertified. No native values.', ['src/statistics/unit_expansion_dictionary.py','src/statistics/unit_expansion_crib.py','tests/test_unit_expansion_dictionary.py'],'Finite source-free dictionary/key qualification, no historical or natural-language inference',bindings)))
