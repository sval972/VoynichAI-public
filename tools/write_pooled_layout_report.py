import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,readgz
r=load('results/E036/v1/results.json');v=load('results/E036/v1/validation.json');assert v['status']=='pass'
p=ROOT/'reports/E036_POOLED_LAYOUT_REPORT.md';assert not p.exists()
primary=[r['configurations'][s+'|strict-v1|witness_matched|ALL_EVA']['original'] for s in ['ZL','IT']]
s='''# E036 — A general line-ending preference transfers across word forms

2026-09-21. Completed bounded development comparison. Both registered primary criteria pass. No decipherment, sound, language, common-letter identity or publication novelty is established.

## Plain-language explanation

A simple shared rule works better than learning a separate line-ending rule for every preceding-letter sequence: among endings transcribed as r or m, m becomes much more likely at the end of a line. Sharing that preference lets the model make better predictions even when it has never seen that particular preceding-letter sequence in its fitting data.

The shared rule improves the earlier character model by about **0.006 bits per character** in both transcriptions, roughly **0.3% of its average prediction loss**. This is a measurable but small improvement across the full text. Separate preferences for individual preceding-letter sequences add another small gain after the shared rule. Thus both broad layout and more specific spelling patterns matter to these predictors.

The gains repeat across the five primary development folds, but some individual folios become worse. These are repeatedly used research data, not a fresh confirmation set. The result tells us how to predict spellings slightly better; it does not tell us whether the two signs share a sound, represent abbreviations, or have any connection to Hebrew.

Next we should test a different explanation: how much remains when comparing the same preceding letters on the same physical folio? The proposed next step uses fixed-count reference tables, not more tuning of this model family.

## Frozen comparison and interpretation

[Protocol](../experiments/E036_pooling_protocol_v1.md) and [registration](../data/metadata/E036_preregistration.json) precede all added model outcomes. Reuse E032's four training cohorts, two intervention masks and five physical-folio development folds. Old five models and their normalized baseline distributions remain unchanged. Each new choice model uses only the other four folds' eligible r/m counts. Native main validation/test material remains computationally untouched.

A surface base means the literal token without its final character; it does not assert a linguistic stem. POOL_LINE shares an interior-versus-last m probability across bases, smoothed toward the global m rate with fixed strength 20. POOL_MARKER uses marked paragraph-end versus unmarked/unknown. The two BASE refinements smooth each base-by-context cell toward its pooled context probability, also strength 20. Empty cells inherit their parent. No hyperparameter search occurred.

All models score the original strings, including unchanged non-r/m tokens, and preserve the baseline r+m probability mass. Lengths and layout are supplied; these are not unrestricted text generators. STA compatibility depends on both hypothetical endings, never the observed outcome. Unseen bases inherit the shared position preference; old E032 LINE backed off to the global choice for such bases. Consequently this comparison measures a different pooling strategy, not evidence that a newly discovered glyph feature was added.

## Primary effect sizes

Equal-physical-folio average bits/character; lower is better. Both panels score 43 physical folios and 679 loci. ZL has 5,647 tokens / 29,522 characters; IT 5,702 / 29,516. The witnesses cover overlapping manuscript material and are not independent replications.

| Model | ZL | IT |
|---|---:|---:|
'''
for model in primary[0]['mean_folio_bpc']:s+=f"| {model} | {primary[0]['mean_folio_bpc'][model]:.9f} | {primary[1]['mean_folio_bpc'][model]:.9f} |\n"
s+='''
Positive gain means first model loss minus second model loss. Every registered contrast is retained:

| Contrast | ZL gain | IT gain | Positive folds ZL / IT | Worse folios ZL / IT |
|---|---:|---:|---:|---:|
'''
for name in primary[0]['contrasts']:
 a,b=[z['contrasts'][name] for z in primary];s+=f"| {name.replace('->',' → ')} | {a['mean_gain']:.9f} | {b['mean_gain']:.9f} | {a['positive_folds']}/5 / {b['positive_folds']}/5 | {len(a['negative_folios'])} / {len(b['negative_folios'])} |\n"
s+='''
The pooled-transfer criterion passes in both witnesses: POOL_LINE beats M2P, BASE, old LINE and POOL_MARKER in average loss, with five positive folds for both required fold contrasts. The separate incremental-base criterion also passes in both primary witnesses with five positive folds. These are prespecified descriptive development gates, not significance tests.

The increment from individual bases is much smaller than the gain from pooling position. It remains useful to retain both explanations rather than claim either generic layout or word-specific spelling fully accounts for the pattern. The general paragraph-marker pool is weaker than line position and even worse than M2P in IT; absence of a paragraph marker is unknown, so this does not disprove true paragraph effects.

## Transfer, fitted rates and capacity

'''
for source,ci,z in zip(['ZL','IT'],[0,1],primary):
 snaps=[readgz(f'results/E036/v1/fit_{ci}_{f}.jsonl.gz')[0] for f in range(5)];rates=[x['pooled_rates']['ALL_EVA']['LINE'] for x in snaps];ct=z['contrasts']['LINE->POOL_LINE'];u=ct['subsets']['unseen'];a=ct['subsets']['affected'];base=z['contrasts']['POOL_LINE->POOL_LINE_BASE'];cap=[x['choices']['ALL_EVA']['choice_rows']['POOL_LINE_BASE'] for x in snaps]
 s+=f"{source}: fitted pooled m probability among the r/m pair ranges from **{min(x['interior'] for x in rates):.1%}–{max(x['interior'] for x in rates):.1%} interior** and **{min(x['last'] for x in rates):.1%}–{max(x['last'] for x in rates):.1%} last** across fitting folds. Unseen bases contribute {u['saved_bits']:.6f} of {a['saved_bits']:.6f} total saved bits over old LINE ({u['saved_bits']/a['saved_bits']:.1%}); these are signed descriptive contributions, not causal fractions. The added base refinement saves {base['subsets']['affected']['saved_bits']:.6f} total bits beyond the pool. POOL_LINE uses three binary choice rows including the global parent; POOL_LINE_BASE uses {min(cap)}–{max(cap)} observed rows.\n\n"
s+='''These conditional pair probabilities are not the probability that any token ends in m. The existing baseline controls total r/m mass. Unseen-base POOL_LINE_BASE and POOL_LINE are mathematically identical; stored differences up to about 4e-15 bits are floating-point roundoff. All four capacity counts for every panel/fold are saved. They describe realized rows rather than a formal complexity penalty; all models share the much larger M2P baseline.

## Every unit and spacing sensitivity

The full sample remains scored even when STA limits which token endings can change. Rows below summarize two distinct gains and the corresponding fold signs. All configurations remain positive on average, with several four-of-five rather than five-of-five sensitivities.

| Cohort / mask | Old LINE → pool | Positive folds | Pool → base refinement | Positive folds |
|---|---:|---:|---:|---:|
'''
for key,c in r['configurations'].items():
 ct=c['original']['contrasts'];a,b=ct['LINE->POOL_LINE'],ct['POOL_LINE->POOL_LINE_BASE'];s+=f"| {key.replace('|',' / ')} | {a['mean_gain']:.9f} | {a['positive_folds']}/5 | {b['mean_gain']:.9f} | {b['positive_folds']}/5 |\n"
s+='''
The split/join cohorts contain 45 folios and 55,199 characters each, but different token boundaries and bases. Their support overlaps; they are sensitivity checks, not extra replications. Negative folds are retained in the machine-readable summaries. For example, strict IT STA base refinement is positive in four folds rather than all five. Some primary folios worsen: old LINE-to-pool has eight negative folios per witness; pool-to-base refinement has thirteen per witness. All names and losses are saved, with no deletions.

The fixed E035 raised-locus omission changes scores only, not fitted counts. All primary contrasts retain their signs and fold counts; old LINE-to-pool remains 0.004381584 ZL / 0.004405154 IT bits/character, and pool-to-base remains 0.000274740 / 0.000249179. Every sensitivity's original and omitted denominators, weighted means, folios, folds and negative cases are preserved. Sparse annotation coverage prevents interpreting the remaining lines as visually unraised.

## Limits and next scientific question

This strengthens the case for a transferable line-position association in this restricted prediction task. It does not separate scribal habit, abbreviation, allography, lexical structure, templates or other mechanisms. A model can predict a distribution while its causal interpretation is wrong. Physical-fold exclusion reduces memorization across evaluation folios, but repeated adaptive use of the same development material prevents a fresh-confirmation claim.

[E037 design](../experiments/E037_design_brief.md) proposes a composition-preserving conditional reference within exact base and physical folio. E031 established sparse support for that question but did not estimate an effect. Its already visible tables must be disclosed; any conditional reference tail is adaptive descriptive calibration under an exchangeability assumption, not independent discovery. Preserve the failed ZL paragraph-conditioned support gate. No new model grid, main-holdout opening or language search follows automatically. H009 identity and H010/H011 botanical/Hebrew hypotheses remain unresolved. E029 remains deferred.

## Verification and preservation

'''
s+=f"Eight synthetic scientific tests pass. An initial exact-equality test failed by one floating-point rounding unit before any native run; the original failure log is preserved and only that test's numerical tolerance changed. One shell-quoting attempt to apply the test fix failed before writing code; the saved repair script then succeeded. No scientific protocol or native model changed. A later read-only inspection initially lacked the project import path and used an unavailable report filename/glob; corrected inspection used PYTHONPATH and the located report.\n\nThe native run took {r['elapsed_seconds']:.2f}s; independent verification {v['seconds']:.2f}s. The verifier reconstructed source events, both eligibility masks and all 40 fitting-panel snapshots, then checked all {v['score_rows']:,} token-panel rows, {v['added_probabilities_and_losses']:,} added probabilities/losses and {v['numeric_checks']:,} numerical comparisons. Maximum absolute difference was {v['maximum_absolute_difference']:.3g}. Baseline M2P probabilities reuse E032's independent audit via exact hashes; M2P was not newly refitted. All {v['prior_unique_hash_checks']} previous unique hashes pass. No GPU/Azure, new images, holdout computation or active long-running job.\n\n"
s+='''Evidence: [full results](../results/E036/v1/results.json), [independent validation](../results/E036/v1/validation.json), [tests](../logs/E036_tests.txt), [preserved initial test failure](../logs/E036_tests_initial_rounding_failure.txt), [artifact seal](../results/E036/report_artifact_manifest.json). Read-only verification: `python tools/verify_pooled_layout.py`. All earlier results remain unchanged.
'''
p.write_text(s,encoding='utf-8')
print('wrote',p)
