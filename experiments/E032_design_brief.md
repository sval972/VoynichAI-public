# E032 design brief: predict r/m choice while preserving original-string probabilities

Created after E031, 2026-09-20. **Design only; not frozen or run.** E031's primary BASE_FOLIO readiness gates pass for both strict matched witnesses, including canonical standalone compatibility. Support remains small and selected; no allograph identity or conditional effect is established.

## Plain-language explanation

There are enough comparable forms to try a small prediction test. We will train on some training folios and predict the original spelling in other training folios. Does knowing whether a token ends a line improve r/m prediction after accounting for the preceding text? The comparison must preserve the original symbols, including the cost of choosing r or m. Simply erasing their difference would make the problem easier without explaining the writing.

## Intended bounded model family

Retain the fixed M2P character model as an original-string baseline; audit its alphabet, unseen-symbol and normalization conventions before protocol freeze. No wider context/smoothing search. Use existing five development folds within main train. All fitting counts and any base vocabulary come only from the fitting folds.

For a nonempty prefix b at the last character position, let the baseline conditional character probabilities be p_r and p_m. Preserve their total mass s=p_r+p_m. Replace only these two probabilities by s*(1-q) and s*q, leaving every other character probability unchanged. q is the fitted probability of choosing m. All earlier character probabilities stay unchanged. For fixed supplied length and layout context, this defines a normalized probability distribution on the original strings when the baseline is normalized. It is not a lossy merger or a model of spaces, stopping, token lengths, or meaning.

Limit the intervention to registered noninitial-token/length/position conditions, with unchanged baseline behavior elsewhere. The exact scope must be frozen before fitting. Include all eligible original token strings in scoring; report the affected r/m subset separately. Do not select evaluation tokens because E031 found both endings or a particular direction there.

Prospective alternatives: unchanged M2P; global smoothed r/m choice; base-conditioned choice; base-plus-line-position choice; a matched-capacity paragraph-marker alternative. Finalize a small fixed list, smoothing/prior strengths, unseen-base backoff and parameter accounting prospectively. Base and line conditions are observed covariates, not known linguistic units. Do not fit per-word exceptions. A historical mechanism claim would need further evidence even if prediction improves.

## Evaluation safeguards

Use strict witness-matched material as the primary source comparison, with separately frozen spacing and standalone-unit sensitivities. E031's variable-stratum filter was based on observed labels and must **not** select evaluation support. Membership/eligibility rules may be reused; fitting-only support rules are needed for anything learned. Report unseen bases, every excluded case, counts of affected events, per-folio/fold results and any negative fold. Do not combine correlated witnesses as independent replications.

Normalize over the same observable strings, with proof and exhaustive small-alphabet fixtures. Check exact preservation of pair mass and other-character probabilities; demonstrate recovery under synthetic line-conditioned variants and behavior when no positional relationship exists. An evaluation-token mutation must not change fitting counts. Verify all out-of-fold probabilities and score differences independently.

The reused training folds support **adaptive development evidence**, not fresh confirmation. The 13-folio primary matched support and few fully populated E031 cells do not establish power for subtle effects. Paragraph-marker absence remains unknown. H008's unsupported metadata causal comparison is not reopened. No original validation/test text is used before a separate frozen confirmation.

## Scientific decision

A stable development gain for the registered line-conditioned model beyond base and comparable alternatives would motivate source/image adjudication and a broader mechanism test. It would not establish common sound, identical meaning, Hebrew, or the juniper reading. Failure or mixed results should be retained without expanding pair choices, context depth or smoothing after the fact.

Before launching, freeze the full protocol and estimate runtime/storage using existing code conventions. Expected small local CPU work; no GPU/Azure request is presently justified. E029 remains the preserved alternative mechanism question. All E031/E030 evidence and original briefs stay sealed.
