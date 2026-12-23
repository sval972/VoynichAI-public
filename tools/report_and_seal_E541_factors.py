from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E541_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E541_output_binding_v1.json')['bindings']};verify_bindings(bindings);a=load('results/E541/v1/independent_factor_footprint_audit.json');s=load('results/E541/v1/summary.json');assert a['status']=='pass' and s['P1_exact_four_factor_family'] and s['P2_additive_disjoint']
for tag in ['E541_COMPLETE_FACTOR_LOCAL_FOOTPRINT_ANALYSIS','E541_INDEPENDENT_FACTOR_FOOTPRINT_AUDIT']:check_guard(tag)
report='reports/E541_LOCAL_FACTOR_EXPLANATION_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E541 — Three local choices explain the equal-length wrong winner

The16known-unit keys form exactly four independent binary factors: unit52, the joint58/59swap, unit101and unit174. Holding the58/59factor at actual leaves exactly the8equal-length6276-event readings. The other three factors have disjoint affected event windows at context0/2/5. Their total and meanlogscore contributions are additive within the fixed1e-7tolerance; both registered structural/locality predictions hold. This is an outcome-informed explanation of exposed known-source results, not a new validation rate.

| Factor | Actual word | Alternate word | Position | Context5alternate-minus-actual total |
|---|---|---|---:|---:|
| Unit52 | निर्दिष्टा | निर्दिष्टं | 219 | +3.6540046840 |
| Unit101 | सिद्धिं | सिद्धिः | 408 | +2.9127512231 |
| Unit174 | काले | कामः | 442 | +7.9173778681 |

Positions are zero-based original known word indices. All three are single-word substitutions with unchanged codepoint/eventlengths. The model prefers every alternate independently at context5; their gains sum to14.4841337752logunits, exactly explaining E540's bestwrong-versus-actual total gap within arithmetic tolerance. This does not independently certify either form's grammar or meaning. Wrong means differing from the preserved literal reference, whose spelling/view parity remains unestablished.

The remaining58/59factor exchanges ड/डं, changing positions295/444/447between दण्ड/दण्डं and adding one weighted codepoint/event. Its alternate creates the other8keys. The fullknownfamilyfactorization retains all originalkeys/positions/unitvalues, not proposed phonetics or primitiveglyphs for Voynich. Actual serves as an explicit audit-only origin; factor choices are not recovered semantic labels.

## Why the local explanation is exact for this score

At orderk, an eventlogprobability depends on that event and at mostkprevious category values. A changed category atjtherefore affects eventsjthroughj+k, clipped to the segmentEND. We use the declared alphabet/UNKview, not rawcharacters that might collapse to the same category. For the three equal-length factors, the affected logterms are pairwise disjoint. Simultaneously applying them cannot change anotherfactor's local conditioning window, so their logtotal effects add. The BooleanMöbius expansion and a separate anchoredlinear-residual check both confirm this over every combination, not merely the winning one. Means also add because eventcounts are equal.

This proves only how this short-context score behaves on these saved alternatives. It does not establish which long-distance syntactic relationships would resolve them, how a larger model would behave, or whether a dictionarycandidate is intended. A preferredscore supplies no meaning; localfrequency preferences may differ across genres, sourceforms or annotations.

Twelve scientificfixtures and2046complete equal-lengthbinarywindow cases verify the support formula, including END, orderzero, emptysequences, overlaps and bounds. Independent audit imports no productiondiagnosticmodule: it checks all paddedwindow signatures, all16factor keys, six score/footprint diagnostics and four word-effect ledgers. Frozen E540probabilities were independently checked there; no new scoring/refit occurs here. All physicalguards clean, no new native/protected text/image/source/GPU/Azure.

## Next step

Treat the frozen characterprior as a limited structural tool, not a fine-decoding judge. Additional independent physical unit constraints and semantic/grammatical relationships are needed; do not tune this exposed control until it wins. Continue exactTRAINimage/frame readiness and preserve alternative illustration/name roles before treating captions as anchors.

## Plain-language explanation

**Question.** Why does the model prefer the wrong answer even when answer lengths are the same?

**Approach.** We separated the possible answers into small independent substitutions and tracked which nearby character predictions each substitution can affect.

**Findings.** Three separate word changes each look better to the model locally. Their advantages add up to its wrong winner's full advantage.

**Limitations.** The model sees short patterns, and this calculation does not judge grammar or meaning. The example is a known reference, not a Voynich reading.

**Next step.** Add independently grounded evidence about writing units and meaning instead of treating a high local language score as a translation.
''',encoding='utf8')
dump(Path('results/E541/retention_validation.json'),dict(status='pass_explanatory_complete_factor_locality',complete_keys=16,binary_factors=4,equal_length_keys=8,local_equal_length_factors=3,disjoint_and_additive=True,toy_window_cases=2046,no_new_scoring_or_native_inference=True))
print(dict(sealed=seal('E541',report,'E541 complete16known keys factor into4binary choices;3equal-length factors have disjoint context0/2/5footprints and additive scores. Each order5alternatepreferred,total14.4841gap;12fixtures/2046windows audited, not semantic judgment.', ['src/statistics/local_factor_diagnostics.py','tests/test_local_factor_diagnostics.py'], 'Outcome-informed exact local-score explanation of complete known-family alternatives',bindings)))
