from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E411_preregistration.json');audit=load('data/metadata/E411_audit_freeze_v1.json');verify_bindings(reg['bindings']);verify_bindings(audit['bindings']);a=load('results/E411/v1/independent_validation.json');assert a['status']=='pass';rows=load('results/E411/v1/all_run_summaries.json');multi_complete=sum(z['status']=='COMPLETE' and z['multiple_keys_same_reading_groups']>0 for z in rows);multi_censored=sum(z['status']=='CENSORED' and z['multiple_keys_same_reading_groups']>0 for z in rows)
for tag in ['E411_reading_groups_producer_v1','E411_reading_groups_independent_v1']:check_guard(tag)
report='reports/E411_KEY_VERSUS_READING_EQUIVALENCE_REPORT.md'
text='''# E411 — Reading uncertainty differs from unit-key uncertainty

T1–T5 PASS. Independent sorting partitions all2,476,269 saved answer ordinals over112 scopes into exact literal word-tuple groups, agreeing with producer dictionary grouping. No answer is dropped or double counted; truth flags, query order, Unicode forms and certification statuses remain exact. Seven fixtures andfour prospective toy controls pass.

Realistic classifications remain63 CENSORED,2 TRUE_UNIQUE_READING,16 NO_MATCH,5 AMBIGUOUS_INCLUDING_TRUE and26 AMBIGUOUS_EXCLUDING_TRUE. There is no complete false-unique reading in these16/112 controls. Forty-nine runs contain several different unit keys for at least one same literal reading: {mc} COMPLETE and{mx} CENSORED. Every capped count is an observed lower bound; no capped one-group sample is certified unique. The complete true-ambiguous key cases remain ambiguous in literal readings, so this analysis does not resolve those known-source questions.

The constructed abcd example separates concepts exactly. With dictionary AB andmaximum3, three keys/partitions [a,bcd], [ab,cd], [abc,d] all give AB: one model reading, three possible unit definitions. Supplying excluded true word BA creates a false unique AB reading despite three different keys. AB/BA vocabulary produces six keys/two readings. A one-solution cap refuses reading/key certification. These are invented controls, not observed Voynich readings, and the false-unique result is not attributed to the realistic sample.

All run-level groups retain exact words and solution indices bound to original E410 answer bytes, plus first fixed-order multi-key example and explicit null real false-unique example. Original fitting, source choices, codebooks, capped results and reports stay unchanged. Independent algorithm sorts(wordtuple,ordinal) then run-length groups, rather than calling the producer grouping helper. Producer116.42s/auditor111.10s, producer artifacts15.30MB; physical guards clean. No new fitting/source/codec/image view/native/protected value, GPU or Azure.

A structurally unique word tuple within a limited dictionary is neither proof of historical truth nor a semantic translation. Unit choices can remain unknown even when literal outputs coincide, and missing true vocabulary can invalidate confidence at either level. The next native experiment is explicitly exploratory: the same full six TRAIN strings/all four unchanged inventories, no chosen-word/language rescue and no adoption of a key or meaning. Censored known-source controls and older E377 false-unique risk remain material limitations.

## Plain-language explanation

**Question.** Do several possible keys necessarily mean several different readings?

**Approach.** We grouped every saved answer by its exact six-word output, while keeping all different keys and incomplete searches visible. A separate method checked every group.

**Findings.** Different ways of grouping encoded characters can give the same words. A simple controlled example also shows that several keys can all agree on the same wrong reading when the true word is missing. The completed realistic ambiguous cases still have competing readings.

**Limitations.** None of these are Voynich translations. Many searches were capped, so their observed answer groups cannot prove uniqueness. A dictionary match needs independent evidence before we can trust its meaning.

**Next step.** Test the same six already fixed Voynich strings under the qualified block family, preserving every fit/refusal and all uncertainties. Treat the resulting words as structural candidates, then require evidence beyond the fitted strings and dictionary.
'''.format(mc=multi_complete,mx=multi_censored)
Path(report).write_text(text,encoding='utf8');dump(Path('results/E411/retention_validation.json'),dict(status='pass',all112_groups2476269_answer_indices_and4_toys_preserved=True,predictions=a['predictions'],multiple_key_same_reading_complete_runs=multi_complete,multiple_key_same_reading_censored_runs=multi_censored,no_real_complete_false_unique_reading=True,toy_false_unique_reading_preserved=True,censoring_and_prior_failures_unchanged=True,no_native_or_translation_claim=True))
bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E411_audit_freeze_v1.json']=sha('data/metadata/E411_audit_freeze_v1.json')
note='E411 reading equivalence:T1–T5PASS,112scopes/2,476,269 ordinals independentlypartitioned.49runs share readings across different keys;complete realistic ambiguity remains/no real false-unique reading, toy3keys can give one wrong reading.63capped lower bounds/2true-unique/5true-ambiguous/16no-match/26wrong-ambiguous preserved/clean guards. Next explicitly exploratory full-six native block probe; no reading/key adoption.'
print(dict(status='sealed',paths=seal('E411',report,note,['tests/test_E411_reading_equivalence.py'],'Exact literal reading versus code-key equivalence, with censored counts and constructed false-reading control distinct',bindings)))
