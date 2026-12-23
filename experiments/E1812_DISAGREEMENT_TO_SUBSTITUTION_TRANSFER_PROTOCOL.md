# E1812 — Do recorded disagreements forecast substitutions on agreed tails?

## Bounded choice

E1811 lacks support for a cross-face position decision.
E1810 predicts cross-line substitution choices but its
two fits trained on other cross-line pairs do not improve
on word frequency. A distinct explanation is that the
choice of substituted symbols reflects recording
ambiguity. Train only on two transcriptions' differences
at the same slot and predict different physical groups'
cross-line substitution choices. Compare symbol-specific
and pair-specific disagreement tendencies and the fixed
lexical baseline. E1697 studies unfamiliar word prediction
without a known donor or site, with no joint advantage
for aligned differences. The present targets are known
words on whole-tail-agreed lines with the site supplied.
Park cross-face support variants and other affinity fits.

One exact E008 derived TRAIN pass per phase. Exact
history lookup is UNKNOWN within coverage and is
reconciled with E008, E1588, E1697, E1794, E1807,
E1809 and E1810. Earlier scopes stay closed. No raw,
images, protected, external source, earlier result
payloads or native retry.

## Alignment-only affinity

For each held physical fold take universally matched
strict slots from the other groups, with matching role
and original spelling class. Keep both original forms
in the common known stock, then apply E1809's joint
spelling equivalence. Keep equal-length word pairs of
length at least three. Deduplicate by physical group and
unordered transformed word pair. Count both observed
symbols at each interior position as exposure. Count
one substitution only if the two complete words differ
at exactly one interior site. The pair count is unordered.
Require at least 15 such observations and eight groups
per fitting fold.

Add one to each symbol's exposure count. The background
probability of an unordered pair of distinct symbols is
proportional to the product of its two exposure counts.
Fit the pair probability by adding 20 background events
to the observed mismatch counts. PAIR multiplies the
lexical weight by the ratio of fitted to background
pair probability. SIGN uses the product of the two
analogous endpoint ratios, with 40 background endpoints
derived from the same background pair law. Both are
fixed before the held score. Neither uses cross-line
outcomes in the fit.

## Held evaluation

Use E1810's jointly transformed, whole-tail-agreed
held cross-line cohort. Supply the known interior
substitution site and template, with at least three
possible symbols in both fixed lexical reference laws.
Exclude any template observed as a mismatch in the
alignment fit for that fold. Score the complete unordered
symbol pair, normalized over the same choices for all
models. Require 250 held events, 20 physical groups and
30 templates per reference. The same fitted tilt is
tested against the two separate lexical laws.

Retain E1810's .02-bit paired score margin, positive
group lower endpoints and all positive deletions against
both rivals. Retain .05 conditional i/e-touch calibration
in full and all deletions. Use 2,000 group draws with
seeds 1812000 and 1812001. The same learned model must
qualify under both reference fits. Otherwise unresolved
or unassessable. A transfer gain would indicate shared
predictive structure with recording disagreements. It
would not identify an underlying letter or prove that
recording differences caused the manuscript's near relatives.

Qualify the exact exposure law and smoothing, template
exclusion, deduplication, known-answer transfer, normalized
held scoring and both full invented phases. Use the
repository's pinned interpreter. Hard 180 seconds and
512 MiB per phase with fold checkpoints and under 16 MiB
output. No language, decipherment or meaning claim.
