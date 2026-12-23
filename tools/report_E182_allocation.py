from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E182/v1');assert load(O/'validation.json')['status']=='pass';s=load(O/'summary.json');report=Path('reports/E182_TRAIN_PAGE_ALLOCATION_REPORT.md');assert not report.exists();records=[]
text='''# E182 — TRAIN words are concentrated by page under two fixed allocation controls

2026-10-03. All registered primary/secondary predictions pass. This is structural evidence under named conditional controls, not a translation, language identity or production mechanism.

## Fixed question and observations

E180 gave small page-memory prediction gains under equal-leaf weighting, with weak pooled/global-lexical comparisons. E182 asks a different question: does the original assignment of literal words to pages have lower complete count-cache loss than conditional redistributions? Keep alpha20, the archived fold-specific M2P baseline, destination page/leaf/fold and every supplied-length slot unchanged. Every word occurrence is used once. Within-leaf redistributions test differences between pages on the same physical leaf; broader fold redistributions also mix vocabularies across leaves. They do not provide the same attribution.

Each scope/view uses exactly199seeded occurrence permutations. A smaller total cache loss is more concentrated under this fixed predictor. The reported tail is (1+null losses no larger than observed+1e-12)/200. Zero such draws gives.005, the resolution floor; it is not an exact probability of the null and does not prove a language. No combined familywise or independent six-replication claim: the six witness/spacing views have four distinct fingerprints, and the three IT views share data and random streams.

| View | Scope | Null draws | Draws in tail | Conditional tail | Mean null minus observed bits | Difference bits/character | Movable slots | Leaves with movable slots | Single-page leaves |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
'''
for scope in ('physical_group','development_fold'):
 for view,z in s['views'].items():
  q=z['scopes'][scope];values=[q['permutations'],q['tail_count'],q['conditional_tail'],q['mean_null_minus_observed_bits'],q['mean_null_pooled_bits_per_character']-q['observed_pooled_bits_per_character'],q['movable_slots'],q['physical_groups_with_movable_slots'],q['single_page_physical_groups']];cells=[str(x) if type(x) is int else f'{x:.8f}' for x in values];text+='| '+view+' | '+scope+' | '+' | '.join(cells)+' |\n';records.append(dict(table='contrast',view=view,scope=scope,values=values,cells=cells))
text+='''
Both all-view registered predictions pass at<=.05. Observed loss beats every registered draw under both scopes. This establishes unusual page allocation relative to those particular exchangeable nulls, including a within-leaf contrast. A difference between leaves alone cannot explain that restricted contrast, but page-level scribal/layout/genre/production/transcription differences remain possible. Global alternative mechanisms have not been ruled out.

| View | Token slots | Characters | Pages | Physical leaves |
|---|---:|---:|---:|---:|
'''
for view,z in s['views'].items():
 values=[z['slots'],z['characters'],len(z['observed']['page_nll_bits']),len(z['observed']['folio_bits_per_character'])];cells=[str(x) for x in values];text+='| '+view+' | '+' | '.join(cells)+' |\n';records.append(dict(table='denominator',view=view,values=values,cells=cells))
text+='''
Every original slot and immobile stratum remains in the score. A stratum is movable only when it spans at least two pages and two literal types. Single-page leaves cannot provide within-leaf page comparisons; these support limits remain in the complete results. Counts across views are overlapping/duplicated observations, not unique independent tokens or pages.

## Verification and interpretation

43scientific fixtures pass. The independent verifier reconstructs all2,388seeded donor vectors, supplied-length/fold/leaf constraints, observed E180page/leaf scores, complete page/leaf null scores, fixed-base invariance, support counts, tails and every predicate. Complete baseline M2P loss is invariant under all redistributions; per-leaf baseline invariance is checked within-leaf. Complete cache NLL avoids a broad redistribution's change in equally weighted leaf baseline difficulty. E180original weights and negative globalLEXcomparisons remain unchanged.

The cache total depends on page word counts and is invariant to within-page word order. This finding therefore does not identify adjacency, grammar, direction, nearby copying or word meanings. It can coexist with E180weak predictive improvements: concentration relative to redistribution and improvement over a strong fitted baseline are different questions. E007's original unsupported hand/Currier/illustration gates stay unchanged; this is a separate fixed question with its own controls.

Only existing sealed TRAIN archive rows were read. No global corpus parse, new sources, CAL/FINAL/native validation/test/unselected/author-test exposure, fitting or cache-strength search. All complete permutation ledgers and negative prior results remain. LR004documents distribution/shuffle prior art; no algorithmic novelty claim.

## Plain-language explanation

**Question.** Are particular words grouped on particular pages more than we would expect after controlled rearrangement?

**Approach.** We kept the pages' word lengths and earlier prediction model fixed. We rearranged words199times in two ways: between pages on the same leaf, and across more leaves. We checked every rearrangement with a separate calculation.

**Findings.** The original page arrangement looks more concentrated than every rearrangement we tried, even when words stay on the same leaf. That is useful evidence that page-level word choice matters in these training records.

**Limits.** We still do not know what the words mean. Different subjects are one possible explanation; differences in writing, layout, transcription or a text-generating process could also matter. The test does not examine word order, and repeated views of the same data are not independent confirmations.

**Next step.** Preserve this fixed result and qualify an analytical allocation-mean control on invented data before any additional native application. Use future controls to distinguish explanations, without retuning this cache or reopening reserved text. Finish the separately registered reader audit before more image training.

[Protocol](../experiments/E182_TRAIN_allocation_protocol_v1.md), [summary and all support counts](../results/E182/v1/summary.json), [validation](../results/E182/v1/validation.json), [prior-art review](LR004_WORD_DISTRIBUTION_REVIEW.md), [original prediction comparison](E180_TRAIN_PAGE_CACHE_REPORT.md).
'''
report.write_text(text,encoding='utf-8');dump(O/'report_table_records.json',records);print(dict(report=report.as_posix(),rows=18,numeric_cells=120))
