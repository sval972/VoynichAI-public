from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E413_preregistration.json');audit=load('data/metadata/E413_audit_freeze_v1.json');verify_bindings(reg['bindings']);verify_bindings(audit['bindings']);a=load('results/E413/v1/independent_validation.json');assert a['status']=='pass'
for tag in ['E413_SOURCE_UNIT_RELATION','E413_SOURCE_UNIT_INDEPENDENT']:check_guard(tag)
report='reports/E413_SOURCE_UNIT_PARSE_RELATION_REPORT.md'
text='''# E413 — A reversible transcription convention can still have ambiguous unit sequences

U1–U5 PASS. All1,890 finite codebook/input cases agree on their complete route sets with independent forward enumeration; ten capped controls refuse absence/uniqueness certification. Eight scientific fixtures pass. Exact preserved E008 source tables, every rule/source line, excluded scope, prefix pair, full graph and route are retained. Independent forward paths and a different occupancy implementation verify the documented global priority converter. No corpus feature, source version, witness, split or tokenization changes.

STA-Eva has45 scoped lowercase rules/35 spelling-prefix pairs; STA-EvaT has55/53. Both are not uniquely decodable over all scoped code sequences: the shortest fixed-order collision is ch. Direct in andiin collisions also exist. This is a proved property of these spelling codebooks, not a discovery of physical manuscript units. A deterministic canonical encoder can remain reversible on its selected outputs even when alternative source-code sequences decode to the same EVA spelling. D(P(word))=word does not establish injectivity of D over every code sequence.

Both tables give the same canonical codes for all six previously exposed TRAIN strings:

| String | Canonical STA codes | All permitted routes |
|---|---|---:|
| okaiin | A1 Q1 A3 G1 | 4 |
| otol | A1 Q2 A1 B2 | 1 |
| otaiin | A1 Q2 A3 G1 | 4 |
| okol | A1 Q1 A1 B2 | 1 |
| okaly | A1 Q1 A3 B2 A2 | 1 |
| otaldy | A1 Q2 A3 B2 B1 A2 | 1 |

The complete word relations and original offset/source-line spans are preserved, including every noncanonical route. All12 native-query canonical roundtrips are exact and included among relation outputs. Other rules in the scoped tables are audited computationally as source definitions only; no new native words/images, protected text, comparative-word fitting, GPU, download or Azure resource. Producer0.15seconds, guards about2.9seconds each; artifacts under0.5MiB and physical guards clean.

E412 imposed globally prefix-free arbitrary groups. That assumption is stricter than these preserved source spelling definitions and cannot be silently substituted for them. Its large ambiguity and old single-character failures remain unchanged. A subsequent lexical experiment must distinguish the deterministic canonical convention from unrestricted table-permitted routes, keep each source table separate, represent a two-character STA identifier as one computational unit, and retain alternative route/key/output combinations. None of these operations supplies glyph, phonetic, historical or semantic truth.

Prior table inspection of i,n,in,iin/s,h,sh informed the registered design and is disclosed. Qualification is finite; explicit collisions prove non-unique decodability, while a failure to find one in the selected spellingwords would have left general unique decodability UNKNOWN. The lowercase context-free scope is not a general bitrans parser. Computationally permitted paths need not all be physically possible handwriting analyses.

## Plain-language explanation

**Question.** Could our chosen way of grouping transcription characters hide other possibilities?

**Approach.** We examined the existing conversion tables without changing them. We listed every way each selected spelling could be built from table entries, then checked the answers with a separate method and many small controlled examples.

**Findings.** Yes. A group such as in can be represented as one table unit or as smaller units. The normal converter chooses one route consistently, but that choice does not make every other route impossible. Two of our six Voynich test strings have four permitted routes each.

**Limitations.** These are transcription rules. We have not established how many actual letters or sounds those groups represent, and have not translated any text.

**Next step.** Test the source-defined units against the same fixed comparative vocabularies, keeping the standard grouping and alternative groupings separate. Require evidence beyond a dictionary fit before treating any candidate as a reading.
'''
Path(report).write_text(text,encoding='utf8');dump(Path('results/E413/retention_validation.json'),dict(status='pass',finite_cases=1890,all_source_rules_graphs_routes_and_exclusions_preserved=True,canonical_native_queries=12,predictions=a['predictions'],source_code_convention_not_intrinsic_units=True,no_tokenization_or_protected_source_change=True));bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E413_audit_freeze_v1.json']=sha('data/metadata/E413_audit_freeze_v1.json');note='E413 source-unit relation:U1–U5PASS/1890finite cases/10cap controls/8fixtures. Both source tables collision-proved non-UD; canonical six identical, okaiin/otaiin4routes each/others1. Allrules/scope/source-lines/graphs retained, no intrinsic-unit truth or tokenization change/clean guards. Next separately frozen source-defined canonical versus alternative lexical fits.';print(dict(status='sealed',paths=seal('E413',report,note,['tests/test_E413_unit_parse_relation.py'],'Source-defined inverse relations versus deterministic canonical transcription convention',bindings)))
