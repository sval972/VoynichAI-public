from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E416_preregistration.json');audit=load('data/metadata/E416_audit_freeze_v1.json');verify_bindings(reg['bindings']);verify_bindings(audit['bindings']);a=load('results/E416/v1/independent_validation.json');assert a['status']=='pass' and a['all_complete_fullsets_equal_independent_root_joins']
for tag in ['E416_NATIVE_SOURCE_ROUTE_PRODUCER','E416_NATIVE_SOURCE_ROUTE_INDEPENDENT']:check_guard(tag)
report='reports/E416_NATIVE_SOURCE_ROUTE_LEXICAL_REPORT.md';text=f'''# E416 — All source-permitted unit routes still give no full-six lexical substitution fit

S1–S5 PASS; all eight native runs complete with zero full key/route/reading answers. Both exact preserved source tables and four unchanged E377 comparative vocabularies, the same six previously exposed TRAIN strings jointly required. Each table permits sixteen combined route tuples for these strings. All128 fixed-route subruns and source DAGs retained, including raw E376 outputs, atomic-unit bijections and full local candidate domains. Every canonical subrun is byte-value equivalent to the earlier E414 output; old zeros/results unchanged.

Independent source-forward route enumeration and fixed-order local-root joins establish all complete answer sets, not just validity of found answers: {a['local_roots']} local candidates across128 subruns, {a['independent_join_nodes']} independent join nodes. Native table routes exactly match E413; all six full input strings preserved, no deletion, word prefix, omission, character merging, source replacement or vocabulary growth. Standard and alternative iin parses are all covered within these source conventions. Qualification remains conditional on the explicit model; none of these table routes is certified physical glyph truth.

The tested family assigns one source-defined unit ID to one literal Unicode codepoint, injectively and consistently across all six strings, with every output word in a fixed limited inventory. Its zero-fit result survives allowing every source-table parse. This rules out that narrow combination here. It does not rule out a historical language, other vocabulary, abbreviations, a noninjective or multiletter mapping, or a different writing mechanism. The two tables give the same alternatives on this selected string set and are not independent manuscript samples. Fit counts cannot rank languages; no semantic translation, sounds, native key or cipher family is established.

E412's many arbitrary-block readings show how extra grouping freedom creates alternatives; its results are preserved, not graded by this different family. E377 false-unique missing-source controls and E410 censored realistic controls remain cautionary evidence about dictionary confidence. This experiment is exploratory, with no adopted key or hidden protected evaluation. Producer21.76seconds/0.14MB, guards23.36seconds/4.90seconds, clean physical events. No new native image/text/protected values, codec, GPU, download or Azure.

Next seek independent constraints rather than loosening this family until a fit appears. The known-medieval reader has not demonstrated reading ability; a separately frozen higher-resolution intervention should first qualify its numerical/geometry pipeline, then compare correct and deliberately wrong image-label pairings. Source-defined convention versus physical writing units remains unresolved.

## Plain-language explanation

**Question.** Could the other groupings allowed by the transcription tables rescue the six-word substitution test?

**Approach.** We tried every allowed grouping combination under each table, keeping all six words together and using the same four comparison vocabularies. A separate search checked the whole result.

**Findings.** No complete assignment works under these rules. The negative result is confirmed even after including all permitted groupings.

**Limitations.** This tests a narrow letter-substitution rule and limited dictionaries. It does not determine the language or show that the manuscript is unreadable. Other writing mechanisms remain possible.

**Next step.** Return to the visual evidence and test whether a reader can learn known medieval writing at higher image resolution. Learning known writing is a prerequisite for trusting any visual claims about Voynich units.
''';Path(report).write_text(text,encoding='utf8');dump(Path('results/E416/retention_validation.json'),dict(status='pass',all8_complete_zero_fits=True,fixed_route_subruns=128,local_roots=a['local_roots'],independent_complete_answer_sets=True,canonical_E414_exact=True,predictions=a['predictions'],no_native_language_rejection_or_translation_claim=True));bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E416_audit_freeze_v1.json']=sha('data/metadata/E416_audit_freeze_v1.json');note='E416 source-route fullsix:S1–S5PASS/all8COMPLETE0fits/all128subruns independently joined.16routecombos eachsource, canonicalE414exact/allgraphs/domainsretained/clean guards. Restrictedmodelzero, no language rejection or intrinsicunits; next qualified knownreader resolution intervention.';print(dict(status='sealed',paths=seal('E416',report,note,['tests/test_E415_source_route_lexical.py'],'Exploratory full-six alternative table-permitted routes, exact zero fits independently established',bindings)))
