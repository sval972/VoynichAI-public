from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E231/v1');v=load(O/'validation.json');s=load(O/'summary.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E231_compiled_channel_key.py')
guards=[check_guard(t) for t in ('E231_compiled_channel_key_v1','E231_independent_compiled_channel_key_v1')]
assert(v['fixtures'],s['instances'],s['key_evaluations'],s['searches'],s['source_identity'],s['source_key_maps'])==(63,2070,12420,24840,64,16)
p=Path('reports/E231_COMPILED_KEY_PARSE_REPORT.md');assert not p.exists()
p.write_text(f'''# E231 — Reuse cipher structure while testing different keys

2026-10-04. Six mathematical gates **{s['gates']}**, joint **{s['joint_compiled_qualification']}**.

## Question and construction

Candidateletter relabeling changes context scores and outputletters, but leaves the possible component/channel topology fixed. Compile positiveedges/reachablebase histories and base-index initial/pair/triple expressions once. Everykey remaps expressionindices into unchangedweights, and lexical comparison uses the mapped outputletters. Exact backward count/mass/bestpath/count/lex and inverse-key targetmass retain allreadingpaths. Separate messages resetcontext; no beam, approximate score or ciphertext deletion. Totalpathmass and bestpathproduct remain distinct artificial objectives, not historical finite-deck likelihood or maximum combinedplaintextmode.

## Results and verification

All63fixtures pass. Everyfield reproduces **12,420E229key evaluations**, **14,148graph records**, **24,840searches** over2070instances, except descriptive score_scope. Alloldobjective/global/localfailures/ties/zerocases remain. Independentliteral compilation reconstruction checks **{s['independent_compilation_streams']}streamtopologies** and **{s['independent_feature_records']}contextfeature records**. The auditor inspects the productionconstructor's data but doesnot call its scorer/search; outputreferences were previously independentlyqualified by E229whole-path enumeration.

ALL64E228fullcipher identity-key resultfields match. SixteenregisteredK23mappingchecks, identityandthreeswaps acrossfour firstnatural language/ratefamilies, match an independentlyrebuilt renamedcodebook run through the separatelyqualified sparsegraph. That reference shares E230mathematics and is not a secondindependentlargelexoracle. Largelexfullindependentlimit remains explicit; no globalK23keysearch is performed.

Guarded primary **{guards[0]['seconds']:.2f}s**, audit **{guards[1]['seconds']:.2f}s**; priorsealed hashes exact/no new physicalfault. Existing sourcefamily/model/normalization/roles/outputs unchanged. No new corpus/native/CAL/FINAL/GPU/Azure/reset/download/publication/contact.

## Limits and next step

This qualifies cheaper exact candidatekey evaluation, not unknown-key recovery or a Voynich codebook. Unknownfamily/language/variablelengthscorecalibration remain unresolved. Next qualify monotonealternating key/reading search, explicitlydistinguishing conditionalfixedreading stops from full-key-neighborhood or globaloptima. Then independentlyregister actual-cipher known-answer recovery withfixedbudget and controls.

## Plain-language explanation

**Question.** Can we test a different key without rebuilding every possible way of grouping the cipher marks?

**Approach.** We keep the unchanged cipherstructure and change only the letter assignments used to score and display readings, then check against the earlier fullcalculation.

**Findings.** All12,420tiny keytests and all64practice-cipher outputs match, as do16specified fullalphabet changes.

**Limitations.** This makes testing keys cheaper. It doesnot tell us the correct key or prove the cipherfamily fits Voynich.

**Next step.** Verify the search's improvement rule and test unknown-key recovery while grouping stays uncertain.

[Protocol](../experiments/E231_compiled_channel_key_protocol_v1.md), [summary](../results/E231/v1/summary.json), [audit](../results/E231/v1/validation.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),numeric_facts=s,plain_language=True,qualified_reference_independence_limits=True))
note='E231compiledkey parser qualified:63fixtures/12420keyevaluations/14148graphs/24840searches exact,2358literalcompilationstreams/15162features,64identity+16K23maps exact. No practicalkey/nativeclaim.'
n=seal('E231',p.as_posix(),note,['src/statistics/compiled_channel_key.py','tests/test_compiled_channel_key.py'],'exact compiled joint-key/parse equivalence; qualified prior literal references/shared sparse K23 mapping reference; no key recovery claim');print(dict(status='sealed',paths=n))
