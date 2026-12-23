_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E002: line-position effects in token encoding length

Protocol version: 1.0, frozen 2026-09-19 before numeric E002 results.
Registration: local prospective plan; not externally timestamped preregistration.
Status: development-split replication/pilot, not a decipherment claim.


## Question and null

Are token encoding lengths at the beginning and end of normal prose lines different from interior lengths, conditional on each line's own token inventory?

H0 is conditional exchangeability: given every eligible line's multiset of tokens, each order is equally probable, jointly under independently permuted lines. This is a null about order. It is not a null of meaningless text. Alternative explanations include writing conventions, layout, morphology/syntax, positional encoding rules, and nonlinguistic generation, as well as transcription artifacts.

The historically discussed direction is longer first tokens. Both edge contrasts are nevertheless tested two-sided so contrary evidence remains visible.

## Data, units, and isolation

Use only the TRAIN/development physical-folio groups from a frozen split manifest. Validation/test groups must not enter baseline aggregate text summaries, feature selection, E002 plots, or sensitivity selection. Reading source metadata for grouping/coverage is permitted; record any broader inspection. All sides/panels and all witnesses of one physical folio remain in the same split. Use the exact split algorithm and group mapping recorded in the manifest. Initial format inspection read f1r/f1v/f2r before split generation; force physical folios f1 and f2 into train and preserve their original hash buckets with an explicit inspection-exposure override reason.

Use ZL as the primary EVA witness and IT as the second-witness sensitivity, selected on provenance/coverage grounds before viewing the effect. Save its URL, retrieval time, raw path, SHA-256, file-format version, and declared alphabet. A second transcription is a measurement robustness check on the same manuscript, not independent historical replication.

A token is a string between accepted apparent spaces under the frozen policy. Length is the count of basic EVA encoding characters. Call this EVA encoding length; it is not automatically physical glyph, phoneme, letter, or linguistic word length. Retain raw locus/text, source line numbers, transcriber ID, page/panel, folio group, locus type/locator, paragraph flags, and inherited metadata.

The [IVTFF specification](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf), retrieved 2026-09-19, governs notation. Reconstruct wrapped file records into loci before analysis; duplicate witness/locus keys require audit. Preserve syntax distinctions during ingestion rather than silently treating them as ordinary punctuation.

## Strict eligibility

Include P0/P1 loci with at least three complete basic-EVA tokens. Exclude the entire locus for uncertain spaces, alternative readings, illegible characters, ligatures, rare/extended codes, unsupported token forms, drawing interruptions, truncation, or ambiguous physical-line status. Exclude nonprose loci, titles, centered/right-justified/free-floating lines, invented loci, and adjacent same-line fragments. If a title or other locus continues an earlier physical line, the earlier locus is affected too; do not count its apparent final token as a verified physical-line ending.

Ordinary comments and recognized paragraph marks do not alone exclude a locus. Never delete an uncertain token and promote its neighbor to the edge. Preserve excluded records for later sensitivity analysis. Describe remaining boundaries as locus edges if physical-line completeness cannot be verified.

Record retained loci/pages/folio groups/tokens and disjoint exclusion counts under a documented priority order, alongside nonexclusive diagnostic flag counts. Tabulate missingness by page and metadata. Strict exclusions do not establish random missingness.

## Estimands

For line i with n_i >= 3 token lengths x_i1, ..., x_in:

```text
m_i       = sum(x_ij for j=2..n_i-1) / (n_i-2)
d_start_i = x_i1 - m_i
d_end_i   = x_in - m_i
T_start   = mean(d_start_i across eligible lines)
T_end     = mean(d_end_i across eligible lines)
```

These line-weighted contrasts have units of EVA encoding characters. Every eligible line receives the same weight. Also report mean first, mean last, and mean within-line interior length. Pooling all interior tokens would change the weighting and is not equivalent.

Start is the primary scientific interest and end is a prespecified companion. Treat them as a two-endpoint family and apply Holm adjustment to the two permutation p-values for significance statements. Report raw effects regardless of significance.

## Permutation procedure

Freeze eligibility, then use seed 20260919 and B = 9,999 draws. Record the RNG implementation/version. In each draw independently uniformly permute the token positions within every line, recomputing both statistics from the same simulated corpus. Duplicate tokens remain separate positions.

Because the statistics depend only on first/last lengths and the total, uniformly sampling an ordered pair of distinct positions per line is an equivalent optimization; derive interior mean from the remaining sum. Verify equivalence on a tiny enumerated case. Do not independently sample first and last with replacement.

For each endpoint use inclusive ties:

```text
p = (1 + count(abs(T_perm) >= abs(T_observed))) / (B + 1)
```

Report B, tail counts, p, Holm-adjusted p, null mean/SD, and 2.5%/97.5% null quantiles. Null quantiles are a null reference interval, not an observed-effect confidence interval. Minimum p is 0.0001, never zero. The plus-one convention follows [Phipson and Smyth (2010)](https://gksmyth.github.io/pubs/PermPValuesPreprint.pdf). Do not increase draws in response to a nearly significant result without a logged new plan.

The conditional null preserves line composition and its associated fixed metadata, but assumes joint invariance under independent line reorderings. It does not represent every dependent historical writing process. Report that narrow assumption.

## Folio uncertainty and sensitivities

Use seed 20260920 and 2,000 bootstrap resamples of physical folio groups with replacement, retaining every eligible line in each sampled folio. Recompute line-weighted contrasts and give percentile 95% intervals as descriptive cluster-bootstrap uncertainty. Folio exchangeability is an approximation, not a random-sampling guarantee. Also report equal-folio weighting: average the line differences within each folio and then across folios.

The following additional sensitivities are planned follow-ups unless explicitly executed. Mark each completed, pending, unavailable, or deviating; do not imply they all ran.

1. Paragraph-initial/final versus other lines, then well-annotated noninitial/nonfinal lines. Missing flags are unknown, not evidence of noninitial status.
2. P0 alone versus P0/P1, removal of page-initial lines, and line-token-count strata 3–5, 6–10, >=11.
3. Signed effects by Currier class, attributed hand, and illustration section. Show their support cross-tabulation before interpreting differences; inseparable categories cannot be assigned separate causal effects.
4. A second witness, both its eligible train set and the intersection of eligible train loci in both witnesses. Shared-locus agreement is robustness of measurement, not independent manuscript evidence.
5. Split and join policies for uncertain spaces, plus an explicitly labeled first-listed-reading policy if needed. Report every policy, not the strongest one. Continue excluding incomplete lines for edge comparisons.
6. A fully sourced alternative unit mapping, separately named and reported alongside encoding-character counts. Do not invent a recovered alphabet from convenient character merges.

Only the two primary endpoints in the initial witness/filter form the confirmatory p-value family for this pilot. Sensitivities should emphasize effects and intervals. Testing many variants needs a new prespecified family, not selective p-values.

## Calibration controls

- Constant-length toy lines must give both effects zero and p = 1.
- Deliberately longer edge tokens must give the expected sign; this is an implementation check, not a power calculation.
- Enumerate a tiny complete permutation distribution and compare support/tail calculations with the implementation, including optimized edge sampling.
- A random within-line permutation of the corpus is a negative-control dataset. One nonsignificant control does not prove calibration; any calibration claim requires repeated independent exchangeable simulations and rejection-rate uncertainty.
- Bijective relabeling of basic EVA characters must leave both effects unchanged.

Save control outputs. Do not interpret manuscript p-values before basic eligibility, invariance, and statistical checks pass.

## Interpretation and falsification

| Outcome | Supported interpretation | Next step |
| --- | --- | --- |
| Effect near zero with narrow interval | A material effect on this sample/measure is unsupported | Report detection limits and pursue another discriminator |
| Large effect relative to within-line permutations | Conditional exchangeability fits poorly | Audit paragraph/layout/witness robustness |
| Effect vanishes outside paragraph boundaries | Aggregate contrast may chiefly reflect paragraph role | Form a paragraph-specific hypothesis |
| Effect varies with witness or boundary policy | Measurement decisions materially affect the result | Audit images and narrow the claim |
| Effect confined to one supported stratum | Result is not uniform across manuscript strata | Investigate and report that restriction |
| Stable effect across planned checks | Robust structural constraint measured | Compare explicit production mechanisms |

No result identifies meaning, language, cipher, or translation. Failure to reject is not proof of exchangeability. No equivalence margin is specified, so this protocol does not support a claim of negligible or absent effects based solely on p > .05.

## Future holdout and outputs

Keep validation/test outcomes unopened during this pilot. Any subsequent confirmatory evaluation needs frozen rules, a new run manifest, and a clear decision about how prior pilot findings determined the test. Public manuscript knowledge and prior literature prevent claiming that historically known effects are novel or entirely blinded.

Save a run manifest containing source/code hashes, exact command, environment, split, parameters, seeds, runtime, eligibility counts, line-level effects, permutation results, bootstrap results, and a report with observations/limitations/deviations. Suggested paths are `results/<run_id>/manifest.json`, `eligibility.json`, `line_effects.csv`, `permutation.json`, and `report.md`; equivalent recorded paths are acceptable. These names do not imply that outputs exist. Keep every artifact under VoynichAI.

## Run checklist

- [ ] Raw source, witness, parser, and split frozen and hashed.
- [ ] Training-only isolation checked; any inspection exposure logged.
- [ ] Physical-line/complete-locus exclusions audited and counted.
- [ ] Statistics and weighting match implementation.
- [ ] Permutation and bootstrap seeds/draw counts recorded.
- [ ] Calibration controls saved; Holm adjustment applied.
- [ ] Effects, uncertainty intervals, and null intervals distinguished.
- [ ] Every sensitivity marked completed/pending/unavailable.
- [ ] Deviations disclosed; registry/state link the result.


## Implementation clarifications recorded before the first result

The strict basic-EVA whitelist is `abcdefghijklmnopqrstuvxyz` (all lowercase Latin characters except `w`), following the maintainer basic-EVA/Cuva table at https://voynich.nu/extra/sp_analysis.html. No raw symbols are rewritten. Truncation notes are excluded when free comments include `truncat`, `cut off`, or `incomplete`. This is not a complete natural-language damage detector; image audit remains required. Exclusion reasons use alphabetical precedence for disjoint counts, with all reasons also counted separately. Floating-point inclusive-tail comparisons use a 1e-12 guard. An absent paragraph mark is reported as marker absent, not proof of a noninitial/nonfinal line. Full null simulation calibration is deferred; the stored shuffled corpus is one implementation control only.
