_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Does one association strength suffice across physical groups?


## What could still change

[E1109](../reports/E1109_Q_PREFIX_REPORT.md) showed an excess of initial q after final y when holding the rest of the second spelling fixed. Doubling the odds improved on uniform placement yet [underpredicted the total](../reports/JUNCTION_ODDS_ADEQUACY.md). Could **any** common positive multiplier with independent stratum assignments adequately describe *how the fixed total divides among groups*? Could a specific alternative with a much wider spread be too variable? Only the actual division of the total could supply the proposed new comparison.

[E1110](../reports/E1110_LOCAL_Q_JOINT_REPORT.md) conditioned further on local cues and measured within-line concentration. [E1112](../reports/E1112_PRODUCTIVE_Q_WORD_REPORT.md) predicted whole words. [E1248](../reports/E1248_Q_LINE_MARGIN_REPORT.md) fixed line and form totals. E1249–50 examined flanks and retention. [E1386](../reports/E1386_CURRIER_BOUNDARY_TRANSFER_REPORT.md) lacked cross-cohort support. [E1418](../reports/E1418_FIXED_Q_COUNT_PLACEMENT_REPORT.md) fixed line counts for placement forecasts. [E1449](../reports/E1449_RECOMBINED_BOUNDARY_COUPLING_REPORT.md) held out ordered pairs. [E1587](../reports/E1587_PHRASE_ORIENTATION_REPORT.md) and [phrase deletion](../reports/GROUP_PHRASE_DECISION.md) concern repeated phrases. All prior decisions stand. None of these provides this test at the E1109 margins.

## Fixed population and known answers

Use only the original native strict TRAIN EVA strata [as defined](E1109_Q_PREFIX_PROTOCOL.md), ZL and IT separately. Every noninitial token in an admitted line is a slot. Strip exactly one leading q if present, excluding empty remainders (zero observed). Match page, exact right remainder and role, SECOND taking precedence over LAST, otherwise INTERIOR. Keep the number marked in every stratum. The preceding y flag is stable under simultaneous reassignments because word endings do not change. Include all deterministic strata. STA duplicates inferential content and supplies no second trial.

| Reading | Slots / strata | Variable slots / strata | Occupied / variable groups | Observed K / uniform mean | Variable group signs +,−,= |
|---|---:|---:|---:|---:|---:|
| ZL | 5,000 / 3,932 | 420 / 94 | 43 / 16 | 728 / 685.159295 | 14,0,2 |
| IT | 12,676 / 8,787 | 1,598 / 273 | 45 / 26 | 1,600 / 1467.221130 | 22,4,0 |

Physical groups need not be independent sheets. Positions, covariates and fixed counts are supplied. No variation of the roster, unit convention, cap, conditioning set or multiplier menu. The aggregate excesses, likelihood contrasts, sign counts and phrase-removal floors are exposed. Each reading retains at least ten positive groups under the specified phrase removal. Only ZL guarantees positive pooled excess after any one variable group omission under that removal. Use no such removal here.

## Distribution and decisions

In a stratum of n slots with y cues and m marks the number of assignments with x overlaps is C(y,x) C(n−y,m−x). Convolve these counts in each physical group g, obtaining W_g(k) including its minimum shift. Define F_g(r)=Σ_k W_g(k) r^k. Multipliers are odds factors on assignments with fixed margins.

* Common uses any one finite r>0 throughout. Under product sampling the group mass is W_g(k) r^k / F_g(r). Given Σk=K the factor r^K and all normalizers cancel.
* Wide independently assigns each group r=1 or 16 with equal chances **before** conditioning. Use half the sum of the two normalized group masses. Form the product, keep total K, then normalize. Averaging conditioned vectors with equal menu weights generally changes the law. The 2-or-8 sensitivity has no decision.

Use exact common conditional marginals, proportional at k to W_g(k) times the coefficient of degree K−k in the product of all other F polynomials. Let μ_g,v_g be their means and variances. Define j_g(k)=min(16, floor((k−μ_g)²/v_g)) for positive v_g and zero otherwise. Use J=Σj_g with the same points under both laws. Compute each joint distribution by multiplying terms of weight mass_g(k) at powers (k,j_g(k)), retaining total K and dividing by its mass. All arithmetic including floors, ties and decisions uses exact fractions or integers. Translating each k requires translating K too.

At the observed allocation, reject common if Pr_common(J≥Jobs | K) ≤ 1/20. Reject wide if Pr_wide(J≤Jobs | K) ≤ 1/20. Retain ties in full. Make both decisions per reading. A rejection removes that specified law as an adequate working description on this diagnostic. Retain both failures if both fail. Leave unchallenged laws open, including both if neither fails. A shared challenge requires both readings to reject the **same** law. Report discordant decisions separately with no shared conclusion on the disputed law or overall choice when readings disagree. Never pool or multiply evidence.

## Limits already visible

The [power release](../reports/DISPERSION_POWER_DECISION.md) clears the four required comparisons. It rules out rejecting both in ZL and retaining both in IT even before considering earlier sign information. The [invented disclosure audit](../reports/SIGN_DISCLOSURE_SUPPORT.md) permitted common-only, wide-only and double rejection at the published sign counts in all four **artificial** layouts. Double retention was impossible there even without signs. The signs reference uniform means before conditioning on K. They can restrict feasible vectors and alter apparent size. In one toy, nominal rejection rises from 3/227 given K to certainty inside a sign pattern. The historical intersection with signs or other prior information is unknown. No promise that the realized comparison remains undetermined by earlier disclosures. Do not retrieve further constraints or recalibrate after the fact.

Tail sizes describe the specified laws conditional on the supplied opportunities and K. No joint error guarantee over two laws, adjusted discovery probability after TRAIN selection, independence across readings, estimate of r, or proof of production, typography, language or meaning follows. Shared line effects, role differences, dependence within sheets, repeated phrases and selection could mimic dispersion. Conversely, little dispersion would not prove homogeneity. Extreme mechanisms may differ on observables discarded by J.

## Minimum future handling if separately approved

A new decision would be needed for any processing. Preserve the [two exact bindings, controls and restrictions](DISPERSION_POWER_INSPECTION.md). Propose only transient split membership, configuration routing, the original EVA group distribution fields and one additional integer per group, `configurations[i].by_group[g].observed` ([writer](../tools/run_E1109.py), [measure](../src/statistics/q_prefix_conditioning.py)). No reading across groups by identity outside a configuration, STA analysis, phrase linkage, source rebuild, other summary fields, ledger, validation or new data. Verify unique keys, schema, historical code and pins, split eligibility, all published support and opportunity checks, individual support, exact total, original sign counts and released power diagnostics. Any shared archive error can survive two reductions.


## Independent invention checks

[Separate implementation](../tools/invented_dispersion_review.py) enumerates labeled slot choices, uses prefix and suffix products without shift removal, clears mixture denominators after rational normalization, and accumulates mass indexed by score then total with endpoint pruning. A separate Cartesian check enumerates assignments and explicit menus with their normalizers. All 56 attainable totals on eight tiny layouts and 310 distinct allocation vectors agreed on scores, normalized masses and inclusive tails, including forced cells and equality at 1/20. This checks the arithmetic only.

Run `python -I -B -S tools/invented_dispersion_review.py check` and individually replace `check` by the following hard-coded invented layout names. [Control cutoffs](../reports/DISPERSION_CONVERSE.md) matched exactly. Sizes and miss probabilities agreed within 10⁻¹⁰ relative to the rounded original benchmark outputs. Measurements include the isolated job on local CPU under 120 CPU seconds, 180 elapsed and 384 MiB per layout.

| Layout | Upper / lower cutoff | Supported J values | CPU s | Elapsed s | Peak MiB |
|---|---:|---:|---:|---:|---:|
| ZL | 21 / 37 | 173 | 0.45 | 0.50 | 16.3 |
| ZL-uneven | 21 / 38 | 180 | 0.56 | 0.59 | 16.3 |
| IT | 31 / 162 | 417 | 22.31 | 22.55 | 60.8 |
| IT-uneven | 30 / 152 | 417 | 20.22 | 20.26 | 61.3 |

The script accepts only inventions. Actual polynomial sizes, coefficient growth, input integrity and a paired production run remain unqualified. Budget and guard each future pass separately after an independent rehearsal. This draft supplies no live entry.
