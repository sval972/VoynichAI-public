# E010: fixed cross-token edge coupling diagnostic, v1

Frozen before E010 numerical outcomes, 2026-09-19. The earlier design brief remains unchanged.

## Plain-language explanation

We ask whether neighboring tokens fit together in a way our saved artificial texts miss. Count which endings occur beside which beginnings, and compare this with shuffled pairings inside the same line. Repeat the identical check on saved model outputs. This tests a possible missing dependency; it does not read or translate a token.

## Scope and predictions

Use exactly the six E003/E005 training views returned by the preserved get_views, with the five existing train-only development folds. No fitting, new generation, eligibility change, parameter search, main validation/test computation or new corpus. Include observed and every saved E006 M2P/M2P_LEX generation (seeds 20261011, 20261012, 20261013) and E009 SU/S1P generation (20261021, 20261022, 20261023): 13 pools per view, 78 total. IT policies are identical correlated controls, not replications.

Prior expectation: observed edge dependence exceeds these independent-token generators after the within-line reference correction. A failure of that expectation is equally reportable. Assess each representation/view/model separately; do not select seeds, tune models or turn this into a family rejection. Published edge-coupling work already exists (E008 primary-source note); generic boundary dependence is not novel.

## Fixed statistic and reference

For each eligible locus with tokens w[0]...w[k-1], form exactly k-1 pairs: last unit of w[i], first unit of w[i+1]. Never pair across loci. Represent units (a) as individual original EVA codepoints, (b) source-specific canonical detailed STA1 unit codes from the checked E008 maps. Convert generated surface strings canonically, not using E009 latent paths. No cross-token fusion. Retain lines with zero/one boundary in the general implementation; they cannot supply useful permutations if fewer than two boundaries. Record denominators and movable-boundary fraction.

Pool all pairs in a view/pool/representation. Primary raw quantity is plugin mutual information in bits per boundary, I=sum n_xy/N * log2(n_xy*N/(n_x*n_y)). Empty support is an error; ignore zero cells, preserve numerical near-zero values. No smoothing. Primary corrected diagnostic D=I - mean(I_perm) over exactly 100 permutations, replicates 0..99. D may be negative; do not clamp it. This is a conditional reference correction, not an unbiased universal estimator, statistical significance threshold or causal effect.

Each replicate independently shuffles the right-edge column among boundary positions within each locus, keeping left edges fixed. Reset RNG for each replicate/pool/representation with seeded('E010-right-edge-v1', observed_view_fingerprint, replicate). Same position permutations across all pools and both representations of a view; identical IT views therefore reproduce exactly. Standard Python Random.shuffle as recorded in runtime provenance. No permutation of whole tokens, no cross-line exchange, and no derivation of a valid shuffled full text is claimed.

This preserves per-line left/right edge inventories, boundary count, line membership and aggregate marginals; it breaks immediate pairing and may disrupt boundary ordinal-position and adjacent-token-length relationships. The original generated texts share exact observed locus/token-length templates; this does not make their edge frequencies, vocabulary, line-specific content or historical sources matched. Corrected generated dependence can differ from zero because length/layout relationships are preserved in original pools and disrupted by the reference. Associations are not uniquely linguistic.

Report raw I, reference mean, reference SD and Monte Carlo SE (SD/sqrt(100)), D, counts and observed-minus-generated D. The SE concerns the permutation mean only, not manuscript sampling or model uncertainty. Do not report p-values, confidence intervals, or seed-range significance. Three seed ranges only describe these saved realizations. Compare within a representation; differing alphabets make magnitude across representations unsuitable for a language-strength ranking. Weight all boundaries equally; no equal-folio or metadata causal contrast is registered.

## Outputs and checks

Save per-locus edges and original length templates for every pool; full joint counts for raw and all 100 permuted pools; every replicate statistic; summaries and model contrasts. Pin existing source generations, maps, split/folds, relevant code, protocol, prior seals and runtime. Fail on missing/duplicate loci, mismatched length/count/order, unsupported tokens, non-train rows, wrong fold or source hash. Checkpoint each completed view; refuse overwriting a prior/partial run. No adaptive exclusions.

Before execution test exact known independent/dependent tables, relabeling invariance, line-boundary exclusion, atomic STA edges, permutation marginal preservation, negative corrected values and invalid support. Independently reconstruct all original/generated pair arrays, all joint counts/permutations and all quantities with an alternate MI calculation; verify exact IT invariance and prior artifacts. A report must include accessible explanation and limits. Use one static scientific figure if useful; visually review and seal the report.

Estimated CPU analysis plus replay: several minutes, conservatively 5-10; storage under 50 MB. No GPU/Azure. Notify before the full run. Stop and preserve failure details if verification fails; no interpretation until repaired and disclosed. A surviving discrepancy motivates a separately frozen cross-token prediction test, not immediate model tuning or decipherment.
